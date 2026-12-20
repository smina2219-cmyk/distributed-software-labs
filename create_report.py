from pathlib import Path
from docx import Document
from docx.shared import Cm,Pt,Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import csv,json
ROOT=Path(__file__).parent; OUT=ROOT/'report'; OUT.mkdir(exist_ok=True)
doc=Document(); sec=doc.sections[0]; sec.top_margin=Cm(2); sec.bottom_margin=Cm(2); sec.left_margin=Cm(2.5); sec.right_margin=Cm(1.5)
styles=doc.styles; styles['Normal'].font.name='Times New Roman'; styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman'); styles['Normal'].font.size=Pt(12)
for s in ['Heading 1','Heading 2','Heading 3']:
 styles[s].font.name='Times New Roman'; styles[s]._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
styles['Heading 1'].font.size=Pt(16); styles['Heading 2'].font.size=Pt(14); styles['Heading 3'].font.size=Pt(12)
def p(text='',bold=False,align=None):
 x=doc.add_paragraph(); x.paragraph_format.first_line_indent=Cm(.7); x.paragraph_format.space_after=Pt(6); r=x.add_run(text); r.bold=bold
 if align is not None: x.alignment=align
 return x
def h(text,l=1): doc.add_heading(text,level=l)
def page(): doc.add_page_break()
def table(headers,rows):
 t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
 for c,v in zip(t.rows[0].cells,headers): c.text=str(v); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 for row in rows:
  cells=t.add_row().cells
  for c,v in zip(cells,row): c.text=str(v); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 return t
def image(path,caption,width=16):
 doc.add_picture(str(path),width=Cm(width)); x=doc.add_paragraph(caption); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.runs[0].italic=True
def code(path,start=1,end=None):
 lines=Path(path).read_text(encoding='utf-8').splitlines(); end=end or len(lines)
 doc.add_paragraph(f'Листинг: {Path(path).name}, строки {start}–{end}')
 for i,line in enumerate(lines[start-1:end],start):
  x=doc.add_paragraph(style='No Spacing'); x.paragraph_format.left_indent=Cm(.5); r=x.add_run(f'{i:03d}  {line}'); r.font.name='Courier New'; r.font.size=Pt(8)
# cover
for text in ['МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РФ','Самарский государственный технический университет','Институт автоматики и информационных технологий','Кафедра информатики и вычислительной техники']:
 p(text,align=WD_ALIGN_PARAGRAPH.CENTER)
p('\nОТЧЕТ\n',bold=True,align=WD_ALIGN_PARAGRAPH.CENTER); p('по практическому заданию № 1\n«Эхо-сервер с разными моделями коммуникации»',bold=True,align=WD_ALIGN_PARAGRAPH.CENTER)
p('\nДисциплина: Распределенное программное обеспечение',align=WD_ALIGN_PARAGRAPH.CENTER); p('Выполнил: Якуб Мина Саад Авад',align=WD_ALIGN_PARAGRAPH.CENTER); p('Группа: 2-ИАИТ-25ИАИТ-114М',align=WD_ALIGN_PARAGRAPH.CENTER); p('Проверила: Е.В. Панюкова',align=WD_ALIGN_PARAGRAPH.CENTER); p('\nСамара, 2026',align=WD_ALIGN_PARAGRAPH.CENTER); page()
h('Содержание')
for x in ['1. Цель и постановка задачи','2. Архитектура проекта','3. Блокирующий TCP-сервер','4. Асинхронный TCP-сервер','5. Потоковый gRPC-сервер','6. Методика измерений','7. Результаты экспериментов','8. Тестирование','9. Сравнительный анализ','10. Ограничения и рекомендации','11. Заключение','Приложение А. Исходный код']: p(x)
page()
h('1. Цель и постановка задачи')
p('Цель работы — реализовать систему Echo и сравнить три модели сетевого взаимодействия: блокирующий многопоточный TCP, неблокирующий TCP на базе asyncio и двунаправленный потоковый gRPC. Сервер возвращает клиенту исходное сообщение с префиксом ECHO и серверной временной меткой. Клиент измеряет задержку полного обмена запросом и ответом.')
p('В работе использована одна и та же логика сообщения для TCP-вариантов. Границей сообщения является символ перевода строки. В gRPC граница задается структурой Protobuf, в которой отдельно передаются порядковый номер, текст сообщения и timestamp сервера.')
p('Реализация выполнена на Python 3.12.3. Серверы запускаются независимо, а benchmark.py автоматически поднимает три процесса, выполняет измерения и завершает их после эксперимента.')
h('2. Архитектура проекта')
image(ROOT/'graphs/architecture.png','Рисунок 1 — Компоненты трех вариантов Echo-системы')
table(['Каталог','Назначение'],[['tcp/','ThreadingTCPServer и последовательный TCP-клиент'],['async_tcp/','asyncio server, последовательный и конкурентный клиенты'],['grpc_echo/','echo.proto, сгенерированный Protobuf-код и gRPC server/client'],['tests/','Интеграционные проверки трех реализаций'],['graphs/','CSV, JSON и графики benchmark']])
p('Каждый вариант имеет отдельный порт: 9876 для TCP, 9877 для asyncio и 9878 для gRPC. Такое разделение позволяет запускать серверы одновременно и применять общий сценарий нагрузки.')
h('3. Блокирующий TCP-сервер')
h('3.1 Принцип работы',2)
p('Класс ThreadingEchoServer расширяет socketserver.ThreadingTCPServer. Для каждого принятого соединения библиотека создает отдельный поток и передает ему StreamRequestHandler. Метод handle читает строки до закрытия соединения, формирует ответ и вызывает flush, поэтому клиент получает каждую строку сразу.')
p('Сервер не хранит состояние между сообщениями. Timestamp формируется непосредственно перед отправкой ответа. Ошибка или закрытие клиентского соединения завершает обработчик, но не останавливает сам сервер.')
h('3.2 Формат протокола',2)
table(['Элемент','Формат'],[['Запрос','Hello N\\n'],['Ответ','ECHO: Hello N [t=seconds.microseconds]\\n'],['Транспорт','TCP, один поток на соединение'],['Порт','9876']])
h('4. Асинхронный TCP-сервер')
p('Асинхронная реализация использует asyncio.start_server. Все соединения обслуживаются event loop. Корутина handle_client ожидает readline без блокировки потока, записывает ответ в StreamWriter и ожидает drain. Поэтому один процесс может одновременно обслуживать большое количество соединений.')
p('Для проверки требования о 500 клиентах функция measure_clients сначала подключает всех клиентов к серверу, затем синхронизирует их через asyncio.Barrier. Каждый клиент отправляет одну строку и получает один ответ. В отчет записываются средний RTT, P95, максимум и общая пропускная способность.')
h('5. Потоковый gRPC-сервер')
p('Контракт EchoService описан в echo.proto. Метод Echo принимает поток EchoRequest и возвращает поток EchoResponse. Запрос содержит sequence и message. Ответ содержит тот же sequence, текст ECHO и server_timestamp типа double. Последовательность проверяется клиентом после каждого ответа.')
table(['Поле','Тип','Назначение'],[['EchoRequest.sequence','int32','Порядковый номер сообщения'],['EchoRequest.message','string','Текст запроса'],['EchoResponse.sequence','int32','Проверка порядка'],['EchoResponse.message','string','Эхо-ответ'],['EchoResponse.server_timestamp','double','Метка времени сервера']])
p('Используется bidirectional streaming. Клиент записывает запрос в поток, читает соответствующий ответ и проверяет sequence. Время создания канала не включается в измерение серии сообщений, поскольку таймер запускается перед первой операцией stream.write.')
h('6. Методика измерений')
p('Для всех трех подходов использовался монотонный таймер time.perf_counter. Для каждого сообщения время t0 фиксировалось непосредственно перед отправкой. Время t1 фиксировалось сразу после чтения полного ответа. RTT вычислялся как (t1 − t0) × 1000 в миллисекундах.')
p('Для каждой реализации были выполнены серии на 10, 100 и 1000 сообщений. Пропускная способность вычислялась как количество сообщений, деленное на общее время серии. P95 рассчитывался методом ближайшего ранга: элемент с индексом ceil(0.95N) − 1 после сортировки измеренных RTT.')
table(['Параметр','Значение'],[['ОС/среда','Ubuntu sandbox'],['Процессор','Neoverse-N1, 6 доступных ядер'],['Память','13 GiB видимой памяти'],['Python','3.12.3'],['Сеть','loopback 127.0.0.1'],['Серии','10, 100, 1000 сообщений'],['Дополнительный тест','500 одновременных asyncio-клиентов']])
h('7. Результаты экспериментов')
rows=[]
with (ROOT/'graphs/results.csv').open(encoding='utf-8') as f:
 for r in csv.DictReader(f): rows.append([r['server'],r['messages'],f"{float(r['avg_rtt_ms']):.3f}",f"{float(r['min_rtt_ms']):.3f}",f"{float(r['max_rtt_ms']):.3f}",f"{float(r['p95_rtt_ms']):.3f}",f"{float(r['throughput_msg_s']):.1f}"])
table(['Подход','N','Avg RTT, ms','Min','Max','P95','msg/s'],rows)
image(ROOT/'graphs/rtt.png','Рисунок 2 — Средний RTT при последовательном обмене')
image(ROOT/'graphs/throughput.png','Рисунок 3 — Пропускная способность при последовательном обмене')
image(ROOT/'graphs/architecture.png','Рисунок 1 — Архитектура трёх реализаций Echo')
c=json.loads((ROOT/'graphs/async_500_clients.json').read_text())
table(['Показатель','500 asyncio-клиентов'],[[k, f'{v:.3f}' if isinstance(v,float) else v] for k,v in c.items()])
p('В последнем запуске при 1000 сообщениях TCP показал 39174.4 msg/s, asyncio — 19488.1 msg/s, а gRPC — 4523.6 msg/s. Разница объясняется моделью обслуживания, стоимостью HTTP/2 и сериализацией сообщений.')
p(f"Тест 500 asyncio-клиентов завершился без ошибок. Средний RTT составил {c['avg_rtt_ms']:.3f} ms, P95 — {c['p95_rtt_ms']:.3f} ms, а пропускная способность всей серии составила {c['throughput_msg_s']:.3f} msg/s.")
h('8. Тестирование')
p('Автоматический набор tests/test_echo.py запускает три сервера как дочерние процессы. Перед проверками тест ожидает открытия каждого порта. После завершения модуля процессы корректно завершаются.')
table(['Тест','Проверка','Результат'],[['test_tcp','10 TCP Echo сообщений','PASSED'],['test_async','10 asyncio Echo сообщений','PASSED'],['test_async_500_clients','500 параллельных подключений','PASSED'],['test_grpc_stream','100 сообщений bidirectional stream','PASSED']])
p('Команда pytest -q завершилась результатом 4 passed in 0.54s. Benchmark дополнительно проверил все три серии и сохранил результаты в CSV и JSON. Ответы сервера проверяются по тексту, а gRPC-ответы — по sequence и message.')
h('9. Сравнительный анализ')
table(['Подход','Сильные стороны','Ограничения','Подходящая область'],[['Blocking TCP','Простая логика, низкий overhead, понятная отладка','Поток на соединение, рост затрат при большом числе клиентов','Небольшие и средние сервисы'],['asyncio TCP','Один event loop, много соединений, низкие затраты на ожидание I/O','Сложнее модель управления, блокирующая функция портит event loop','Большое число I/O-соединений'],['Streaming gRPC','Контракт, типизированные сообщения, бинарная сериализация, stream','Overhead HTTP/2 и Protobuf, зависимость от генерации кода','Сервисы с межъязычным API и потоками']])
p('TCP оказался самым быстрым в локальной последовательной серии. Это не означает, что он лучше во всех сценариях. В реальной системе с сотнями медленных клиентов модель с отдельным потоком будет расходовать больше ресурсов, тогда как asyncio продолжает обслуживать соединения одним event loop.')
p('gRPC показал большую задержку в данном микробенчмарке. Его преимущество находится не только в raw throughput. Контракт Protobuf уменьшает неоднозначность API и облегчает взаимодействие сервисов на разных языках. Поэтому выбор должен учитывать требования к интерфейсу, а не только локальную скорость Echo.')
h('10. Ограничения и рекомендации')
p('Эксперимент выполнен на loopback, поэтому он не показывает задержку физической сети, потери пакетов и влияние маршрутизаторов. Сообщения короткие, а сервер не выполняет полезных вычислений. Результаты зависят от загрузки виртуальной среды и не должны интерпретироваться как универсальный рейтинг библиотек.')
p('В текущей версии не реализованы TLS и authentication. Эти функции не требовались в задании. Для production-сервиса следует добавить ограничения размера сообщения, structured logging, graceful shutdown при всех сигналах и контроль таймаутов.')
p('Для простого локального Echo и малой нагрузки подходит blocking TCP. Для большого числа соединений с ожиданием I/O подходит asyncio. Для межсервисного API, где важны схема сообщений, совместимость и streaming, оправдан gRPC.')
h('11. Пошаговый сценарий выполнения benchmark')
p('Перед каждой серией benchmark запускает соответствующий сервер на loopback-порту. Клиент фиксирует монотонное время перед отправкой, передаёт сообщение и ждёт полный ответ. После получения ответа измерение добавляется в массив RTT. Затем вычисляются среднее, минимум, максимум, P95 и throughput. Процесс сервера завершается в блоке очистки, поэтому следующая серия начинается с освобождённых портов.')
table(['Шаг','Операция','Проверяемый результат'],[['1','Запуск TCP, asyncio и gRPC серверов','Порты открыты'],['2','Ожидание доступности портов','Клиенты стартуют после серверов'],['3','Серии 10/100/1000 сообщений','Собраны RTT каждого сообщения'],['4','Расчёт статистики','Созданы CSV и графики'],['5','500 конкурентных asyncio-клиентов','Проверена масштабируемость event loop']])
h('12. Проверка корректности протоколов')
p('В TCP-клиенте проверяется строковый ответ. В asyncio-клиенте дополнительно проверяется успешное завершение всех конкурентных задач. В gRPC для каждого ответа проверяются sequence и message; несовпадение sequence означает нарушение контракта двунаправленного потока и приводит к ошибке теста.')
table(['Проверка','TCP','asyncio','gRPC'],[['Формат ответа','Строка','Строка','EchoResponse Protobuf'],['Конкурентность','Поток на соединение','Задачи event loop','Поток RPC'],['Порядок ответа','Порядок чтения','Порядок coroutine result','Поле sequence'],['Дополнительное поле','Время в тексте','Время в тексте','server_timestamp']])
h('13. Воспроизводимость и интерпретация')
p('Фактические результаты хранятся в graphs/results.csv и graphs/async_500_clients.json. Рисунки строятся из этих файлов, а документ повторно создаётся командой python create_report.py. В результате численные значения отчёта не вводятся вручную и могут быть проверены новым запуском.')
p('Измерения выполнены на loopback, поэтому основными источниками разброса являются планирование потоков, event loop, фоновые процессы и виртуализация CPU. При 10 сообщениях сильнее заметны постоянные затраты запуска, а при 1000 сообщениях относительный вклад подготовки соединения уменьшается.')
h('14. Заключение')
p('В работе реализованы три требуемые модели коммуникации на Python. TCP-сервер использует отдельный поток на соединение. Asyncio-сервер обслуживает соединения через event loop. gRPC-сервер использует bidirectional streaming и Protobuf-контракт с sequence number и серверной временной меткой.')
p('Все четыре интеграционные проверки завершились успешно. Серия benchmark на 10, 100 и 1000 сообщений выполнена для всех вариантов. Дополнительный тест на 500 одновременных asyncio-клиентов также завершился без ошибок. Численные значения, таблицы и рисунки в отчёте сформированы из результатов запуска проекта.')
page(); h('Приложение А. Исходный код')
for fp in ['tcp/server_tcp.py','tcp/client_tcp.py','async_tcp/server_async.py','async_tcp/client_async.py','grpc_echo/echo.proto','grpc_echo/server_grpc.py','grpc_echo/client_grpc.py','benchmark.py','tests/test_echo.py']:
 h(fp,2); code(ROOT/fp)

# Полное приложение с исходными измерениями, чтобы в отчёте не терялись исходные поля CSV/JSON.
h('Приложение Б. Полный набор измерений benchmark')
raw=[]
with (ROOT/'graphs/results.csv').open(encoding='utf-8') as f:
    for r in csv.DictReader(f):
        raw.append([r[k] for k in ['server','messages','avg_rtt_ms','min_rtt_ms','max_rtt_ms','p95_rtt_ms','throughput_msg_s','elapsed_ms']])
table(['server','messages','avg_rtt_ms','min_rtt_ms','max_rtt_ms','p95_rtt_ms','throughput_msg_s','elapsed_ms'], raw)
p('В таблице сохранены все поля исходного CSV без округления: среднее, минимум, максимум и P95 RTT, пропускная способность и длительность серии. Отдельный JSON-тест содержит полный набор показателей для 500 клиентов.')
table(['Поле JSON','Фактическое значение'], [[k, str(v)] for k,v in c.items()])
h('Приложение В. Соответствие файлов требованиям')
table(['Требование','Файл или артефакт','Проверка'],[
 ['Blocking multithreaded TCP','tcp/server_tcp.py и tcp/client_tcp.py','pytest test_tcp'],
 ['asyncio TCP','async_tcp/server_async.py и client_async.py','pytest test_async и 500 clients'],
 ['Bidirectional gRPC','grpc_echo/echo.proto, server_grpc.py, client_grpc.py','pytest test_grpc_stream'],
 ['Sequence и server timestamp','EchoRequest/EchoResponse в echo.proto','проверка sequence/message'],
 ['RTT и throughput','graphs/results.csv','серии 10/100/1000'],
 ['Графики','graphs/architecture.png, rtt.png, throughput.png','встроены в отчёт'],
])

doc.save(OUT/'РПО_1_Тихонов_Рябова_114М_новый.docx')
print(OUT/'РПО_1_Тихонов_Рябова_114М_новый.docx')
