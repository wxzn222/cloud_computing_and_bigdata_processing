from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT.parent / '云计算与大数据处理_实验报告模版.docx'
OUTPUT = ROOT / 'submissions/lab07/01_实验报告/实验报告_何嘉欣_2410311411.docx'
IMAGES = ROOT / 'outputs/lab07/report_images'
REPO = 'https://github.com/wxzn222/cloud_computing_and_bigdata_processing'
DIFF_TEXT = (ROOT / 'outputs/lab07/changes.diff').read_text(encoding='utf-16').strip()

doc = Document(str(TEMPLATE))
doc.core_properties.title = '云计算与大数据处理实验报告：实验七 数据服务部署与可观测性'
doc.core_properties.author = '何嘉欣'
doc.core_properties.subject = '实验七 数据服务部署与可观测性'
doc.core_properties.last_modified_by = '何嘉欣'

cover_values = {
    '实验名称': '实验七　数据服务部署与可观测性',
    '实验日期': '2026年12月12日',
    '专业': '计算机科学与技术',
    '班级': '24计科4',
    '学号': '2410311411',
    '姓名': '何嘉欣',
    '指导教师': '刘锦行',
}
for row in doc.tables[0].rows:
    key = row.cells[0].text.strip()
    if key in cover_values:
        cell = row.cells[1]
        cell.text = ''
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(cover_values[key])
        run.font.name = '宋体'
        run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(12)
        run.font.bold = False
        run.font.color.rgb = RGBColor(0, 0, 0)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

cover_table = doc.tables[0]._tbl
seen_cover = False
for child in list(doc.element.body.iterchildren()):
    if child is cover_table:
        seen_cover = True
        continue
    if seen_cover and child.tag != qn('w:sectPr'):
        doc.element.body.remove(child)

normal = doc.styles['Normal']
normal.font.name = '宋体'
normal._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor(0, 0, 0)
normal.paragraph_format.line_spacing = 1.3
normal.paragraph_format.space_after = Pt(4)


def set_run_font(run, name='宋体', size=10.5, bold=False):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def para(text='', bold=False, size=10.5, align=None, name='宋体', space_after=4,
         first_line=True):
    paragraph = doc.add_paragraph()
    paragraph.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.space_after = Pt(space_after)
    if first_line:
        paragraph.paragraph_format.first_line_indent = Pt(size * 2)
    if text:
        run = paragraph.add_run(text)
        set_run_font(run, name, size, bold)
    return paragraph


def heading(text, level=1):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    paragraph.paragraph_format.space_after = Pt(5)
    run = paragraph.add_run(text)
    set_run_font(run, '黑体', {1: 16, 2: 12.5, 3: 11}[level], True)
    return paragraph


def bullet(text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.42)
    paragraph.paragraph_format.first_line_indent = Inches(-0.2)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run('• ' + text)
    set_run_font(run, '宋体', 10.5)
    return paragraph


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.insert_element_before(
        shd, 'w:noWrap', 'w:tcMar', 'w:textDirection', 'w:tcFitText', 'w:vAlign',
        'w:hideMark'
    )


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        element = OxmlElement(f'w:{edge}')
        element.set(qn('w:val'), 'single')
        element.set(qn('w:sz'), '4')
        element.set(qn('w:space'), '0')
        element.set(qn('w:color'), '808080')
        borders.append(element)
    tbl_pr.insert_element_before(
        borders, 'w:shd', 'w:tblLayout', 'w:tblCellMar', 'w:tblLook', 'w:tblCaption',
        'w:tblDescription'
    )


def set_cell_text(cell, text, bold=False, size=8.4, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ''
    paragraph = cell.paragraphs[0]
    paragraph.alignment = align
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(str(text))
    set_run_font(run, '宋体', size, bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(headers, rows, widths=None, font_size=8.4):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = 1
    table.autofit = False
    set_table_borders(table)
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        set_cell_text(cell, header, True, font_size, WD_ALIGN_PARAGRAPH.CENTER)
        shade(cell, 'E7E6E6')
        if widths:
            cell.width = Inches(widths[index])
    for row_data in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row_data):
            set_cell_text(cells[index], value, False, font_size)
            if widths:
                cells[index].width = Inches(widths[index])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def code_block(text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(5)
    paragraph.paragraph_format.line_spacing = 1.0
    lines = text.splitlines()
    for index, line in enumerate(lines):
        run = paragraph.add_run(line)
        set_run_font(run, 'Consolas', 8.2)
        if index < len(lines) - 1:
            run.add_break()


def image_with_caption(filename, caption, max_width=5.55, max_height=6.75):
    path = IMAGES / filename
    if not path.is_file():
        raise FileNotFoundError(path)
    with Image.open(path) as image:
        pixel_width, pixel_height = image.size
    scale = min(max_width / pixel_width, max_height / pixel_height)
    draw_width = pixel_width * scale
    draw_height = pixel_height * scale
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(5)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.keep_with_next = True
    paragraph.add_run().add_picture(
        str(path), width=Inches(draw_width), height=Inches(draw_height)
    )
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    run = cap.add_run(caption)
    set_run_font(run, '宋体', 9)


def force_black(paragraphs):
    for paragraph in paragraphs:
        for run in paragraph.runs:
            run.font.color.rgb = RGBColor(0, 0, 0)


doc.add_page_break()
heading('实验七　数据服务部署与可观测性', 1)
para('本报告记录本人学号 2410311411、实验/项目号 07 的完整实验过程。实验在 Windows 11 笔记本上运行“模拟服务使用分析与规则查询平台”的真实 HTTP 服务，由同一台计算机的客户端调用健康检查、问答、统计、指标和证据页面；随后核对数据来源、权限与版本缓存、测量 20 次真实请求，并完成固定统计短语的局部代码改动和一次 422 故障记录。')
para('本实验选择本机原生 HTTP 路径，没有运行 Docker；服务使用默认的证据摘录生成器，没有加载本地模型权重。因此报告中的毫秒值表示 HTTP、索引读取、检索和摘录开销，不是自然语言生成速度。Docker 与模型计量均为课程中的可选拓展，未执行的项目不会写成已经完成的证据。')

heading('一、实验目标、输入输出与软件', 1)
heading('1.1 整个实验在做什么', 2)
para('整个课程先构造数据湖、批处理与增量汇总，再构造可追溯的知识索引和证据问答。实验七把这些前序能力封装成一个可以启动、调用、测量和排障的 HTTP 服务：客户端用 JSON 请求查询业务规则或服务统计，服务返回结构化数据和证据身份；观测层记录状态码、错误数、延迟分位数和缓存命中情况。')
para('实验一的重点是建立云端数据接口与可复现环境，实验七则把已有成果部署为服务并解释它的运行边界。二者不是重复劳动：前者回答“数据和环境是否可复现”，后者回答“同一套能力怎样被其他程序调用，以及怎样证明它现在确实可用”。')

heading('1.2 输入、输出与软件', 2)
add_table(['输入或输出', '内容与作用'], [
    ['data/indexes/knowledge.json', '实验五形成的版本化知识索引；本次为 lexical，13 个片段。'],
    ['data/gold/realtime_service.json', '实验四形成的服务统计快照，包含 requests、input_tokens、output_tokens。'],
    ['coursekit/service.py', 'FastAPI 服务、问答路由、固定统计工具、缓存、指标和证据保存实现。'],
    ['HTTP 请求', 'GET /health、/stats、/metrics；POST /ask。请求体是 question 与 role。'],
    ['运行证据', '同名 JSON/HTML 文件保存学号、实验号 07、run_id、真实响应和状态码。'],
    ['报告输出', 'DOCX/PDF 中包含全部截图、代码 diff、测量表、分析题和仓库地址。'],
], widths=[2.0, 4.25], font_size=8.4)
para('实际使用 Windows 11、PowerShell、Python 3.12、Uvicorn、FastAPI、Chrome 148、Microsoft Word 和 Git/GitHub。Python 负责课程工具和服务进程，PowerShell 负责启动与调用，Chrome 打开 capture 生成的原生 HTML 证据页并截取真实结果，Word 按模板排版，Git 用于推送报告与改动。')

heading('二、环境、启动与身份', 1)
heading('2.1 服务启动', 2)
para('实验开始先登记学号与实验号 07。终端 A 设置实验编号并保持 Uvicorn 进程运行，终端 B 在同一目录发送客户端请求。两个终端不是两个服务：终端 A 的进程负责监听端口，终端 B 只是调用者。若只开一个终端，服务前台会持续占用该窗口，无法同时执行后续客户端命令。')
code_block('python -m uvicorn coursekit.service:app --host 127.0.0.1 --port 8000')
para('启动身份 run 为 c4cc0ffb7ff940b38434ab19d9aaf368。服务只绑定回环地址 127.0.0.1:8000，没有开放到公网或班级共享网络。进程、地址、路由和请求体是四个不同对象：进程存在不等于端口已监听，端口可访问也不等于指定路由返回了正确数据。')
add_table(['项目', '实测值'], [
    ['启动命令', 'python -m uvicorn coursekit.service:app --host 127.0.0.1 --port 8000'],
    ['监听地址', '127.0.0.1:8000'],
    ['健康检查', 'HTTP 200，status=ready'],
    ['身份边界', 'authentication=simulated_role_loopback_only'],
    ['索引', 'lexical，chunks=13'],
    ['索引版本', 'e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb'],
    ['知识数据版本', '386bb12fb56fb2ed0e7e503fb640b73a497ebc04f72a31a152aa82cee0f5b47b'],
    ['统计数据版本', 'd9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c'],
], widths=[1.55, 4.7], font_size=8.2)
image_with_caption('01-start.png', '图 1  本人学号、实验号 07 与服务启动身份记录', max_width=5.55, max_height=2.9)
image_with_caption('02-index.png', '图 2  索引核对：lexical 模式、13 个片段与真实 run_id', max_width=5.35, max_height=4.25)

heading('2.2 健康状态与生成器边界', 2)
para('健康请求返回 200，status=ready，并同时给出知识索引版本与知识数据版本。这里的 ready 表示进程已启动、必要文件和索引可以被读取，不代表真实自然语言模型的生成能力已被验证。本服务的 generator 字段固定为 extractive，答案由证据原文摘录组成；role 也仅由请求体自报，适合本机教学，不是生产级认证。')
image_with_caption('03-health.png', '图 3  /health 的真实 200 响应与 simulated_role_loopback_only 边界', max_width=5.05, max_height=4.1)

heading('三、HTTP 问答、统计与数据路线', 1)
heading('3.1 /ask 的请求与响应', 2)
para('第一次调用使用问题“模拟服务的用户每周CPU推理配额是多少分钟？”，role=public。服务返回 200，cache_hit=false，generator=extractive，答案包含“每个用户每周有120分钟CPU推理时间”，引用为 quota@v2:0-54。第二次发送完全相同的问题后，cache_hit=true，答案和引用保持一致。')
add_table(['字段', '实测值', '含义'], [
    ['状态码', '200', '请求结构合法且服务完成处理'],
    ['role', 'public', '本机教学模拟角色'],
    ['answer', '包含 120 分钟配额', '证据摘录，不是自由生成文本'],
    ['citations', 'quota@v2:0-54', '答案使用的文档版本和字符偏移'],
    ['data_version', '386bb12f…b47b', '知识源文件身份'],
    ['index_version', 'e6a6b9a7…c5eb', '索引身份'],
    ['cache_hit', '首次 false；再次 true', '同进程、同身份的第二问命中缓存'],
    ['threshold', '0.13', '证据门控阈值'],
], widths=[1.25, 1.65, 3.35], font_size=8.2)
image_with_caption('04-quota-first.png', '图 4  配额问答首次请求：200、quota@v2:0-54、cache_hit=false', max_width=3.25, max_height=6.75)
image_with_caption('05-quota-cache.png', '图 5  相同问题第二次请求：答案不变、cache_hit=true', max_width=3.25, max_height=6.75)

heading('3.2 /stats、固定工具与磁盘快照一致性', 2)
para('直接 GET /stats 得到 tool=service_stats，统计文件 SHA-256 为 d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c。使用固定短语“查询实时服务统计”触发同一工具时，三行数据与直接 /stats 完全相同；随后用 Python 读取 data/gold/realtime_service.json 并计算磁盘哈希，结果与 HTTP 的 data_version 相同，rows_equal=True。')
add_table(['service', 'requests', 'input_tokens', 'output_tokens'], [
    ['assistant', '14009', '12633388', '4310320'],
    ['batch', '2023', '1816567', '616515'],
    ['search', '3970', '3568992', '1219714'],
], widths=[1.55, 1.25, 1.65, 1.7], font_size=8.8)
para('三处一致性不是把数字抄到两个地方，而是同一份字节的三个观察面：HTTP 响应同时返回哈希和 rows，固定工具复用同一函数，磁盘核对则对原始文件重新计算 SHA-256。这样既核对数字，也核对数据版本，避免“表格看似一样但来源已经换了”的问题。')
image_with_caption('08-stats.png', '图 6  直接 /stats 返回固定工具名、数据版本和三行真实统计', max_width=4.6, max_height=4.7)
image_with_caption('09-stats-consistency.png', '图 7  HTTP data_version 与磁盘 SHA-256 一致，rows_equal=True', max_width=4.8, max_height=4.7)

heading('3.3 两条输入路线', 2)
add_table(['路线', '从输入到 HTTP 输出的步骤', '为什么这样分层'], [
    ['服务统计路线', '合成服务事件 → 清洗 Parquet → 实验04 SQLite/增量汇总 → realtime_service.json → 固定只读工具 → /stats 或 /ask 的 service_stats 响应', '数字必须来自确定的数据库快照与哈希，不能让生成器猜。'],
    ['规则问答路线', '虚构规则记录 → 版本与可见性过滤 → 知识索引 → 检索证据 → 门控与摘录 → /ask 响应', '政策问题需要语义检索和可追踪引用，而不是直接查询统计表。'],
], widths=[1.15, 3.45, 1.65], font_size=8.2)
para('两条路线在服务层汇合，但不互相替代。统计路线回答“有多少请求、用了多少 token”，规则路线回答“文档规定了什么”；前者要求可重复的权威数字，后者要求证据片段和引用。实验最后没有把数据库数字交给生成器复述，也没有让固定工具处理任意自然语言问题。')

heading('四、权限、版本与缓存', 1)
heading('4.1 运行前预测与角色对照', 2)
para('运行前预测：internal 已缓存的内部维护答案不能给 public 复用，因为缓存身份必须包含 role；如果 key 只包含问题，公开调用者就可能拿到内部答案。实际结果与预测一致：同一问题“内部维护窗口是什么时间？”在 public 下返回 200，但 refused=true，refusal_reason=insufficient_authorized_evidence，citations=[]；在 internal 下返回 200，refused=false，引用 maintenance@v1:0-64。')
image_with_caption('06-maintenance-public.png', '图 8  同一内部维护问题在 public 角色下拒答且无引用', max_width=3.1, max_height=6.75)
image_with_caption('07-maintenance-internal.png', '图 9  同一问题在 internal 角色下接受并引用 maintenance@v1:0-64', max_width=3.1, max_height=6.75)
para('这不是简单的字符串黑名单：检索前的可见性过滤决定候选资料范围，门控再决定是否有足够授权证据。role 自报在本机实验中可以改变可见性，但它不是认证；“能自报 internal”与“已被服务端认证为 internal”是两件事。')

heading('4.2 缓存键组成与版本校验顺序', 2)
para('缓存键对规范化问题、role、知识数据版本、索引版本、生成器、统计版本、学号和实验号计算 SHA-256。规范化只压缩连续空白，不改变问题语义。用“配额”分别测试 public/internal 与 d1/d2，得到三个不同哈希：23598121…d40、884d8e6a…d20、dd8b442a…b0f，证明角色或数据版本变化会产生新的缓存身份。')
image_with_caption('10-cache-key.png', '图 10  角色不同、数据版本不同时缓存键三行均不同', max_width=4.65, max_height=4.4)

code_block('identity fields: question, role, data_version, index_version,')
code_block('generator, stats_version, student_id, experiment_id')
code_block('return sha256(json.dumps(identity, ensure_ascii=False)).hexdigest()')
para('ask_payload() 先调用 current_index()，校验源文件、索引和统计版本，再计算 key 并查缓存。如果先返回缓存、后验版本，数据变化后可能把旧答案、旧引用或旧权限结果返回给当前请求；即使答案文本没有明显错误，它也已经不代表当前输入。哈希只负责稳定标识，安全来自身份字段完整和校验顺序正确。')

heading('4.3 容量 2 的观察', 2)
para('把容量临时改为 2 后，按 A、B、C、A 调用三个不同公开问题，记录为 A:false、B:false、C:false、A:false，命中序列 F、F、F、F。原因是 A、B 填满后，插入 C 时删除最早插入的 A；再次插入 A 时又删除 B，所以最后的 A 仍未命中。观察完成后恢复默认容量 256 并重启服务，最终 20 请求在统一配置下完成。')
para('需要说明：A、B、C、A 本身不能单独区分 FIFO 和 LRU，因为在 LRU 下 C 也会把 A 挤出，最后的 A 同样未命中。区分序列应使用 A、B、A、C、A：FIFO 下最后一个 A 未命中，LRU 下因 A 被访问过而会保留。本实验结合源码中的 _CACHE.pop(next(iter(_CACHE))) 判断当前策略是删除最早插入项，属于 FIFO，而不是 LRU。')
image_with_caption('11-cache-capacity.png', '图 11  容量 2 时 A、B、C、A 全部 cache_hit=false 的真实记录', max_width=5.0, max_height=4.4)

heading('五、20 次真实请求、指标与边界', 1)
heading('5.1 测试条件', 2)
para('测试客户端使用真实 HTTP、串行 concurrency=1 发送 20 次请求，每五次中一次调用统计工具，其余请求复用两个业务问题。测试前服务身份正常，server_metrics_before 显示 requests=3、errors=0、cache_hits=0、cache_entries=0；因此业务缓存是冷启动，20 次结果中的 18 次命中来自本次客户端自身的重复问题，而不是先前业务预热。')
add_table(['指标', '实测值', '解释'], [
    ['请求数 / 并发', '20 / 1', '本次客户端顺序发送'],
    ['errors / error_rate', '0 / 0.0', '20 条明细状态全部为 200'],
    ['p50_ms', '13.1657', '一半样本不高于该值'],
    ['p95_ms', '14.6537', '20 条样本的位置分位，不能当作长期尾部'],
    ['wall_seconds', '0.274551', '整组请求墙钟时间'],
    ['throughput_requests_per_second', '72.8461', '本次串行客户端速率'],
    ['cache_hits / cache_hit_rate', '18 / 0.9', '两个不同业务 key 的重复访问'],
], widths=[2.25, 1.5, 2.5], font_size=8.4)
image_with_caption('15-benchmark.png', '图 12  20 次真实 HTTP 请求的汇总指标与逐条状态', max_width=3.05, max_height=6.75)

heading('5.2 服务端指标口径', 2)
para('load_test 的服务端指标 before 为 requests=3，after 为 requests=24，增量为本次业务请求及伴随观测请求；after 中 cache_hits=18、cache_misses=2、p50=11.2185 ms、p95=12.9445 ms。最终再读取 /metrics 时，累计 requests=25、errors=0、cache_hits=18、cache_misses=2、p50=11.1328 ms、p95=12.9116 ms、cache_entries=2。')
para('服务端累计值包含健康检查和指标请求，不能被当作“20 次业务请求”的同一分母。客户端 p50/p95 还包含本机网络、JSON 序列化与等待；服务端 middleware 的计时范围不同，所以两组数值不应强行相等。')
image_with_caption('16-metrics.png', '图 13  最终 /metrics：25 次累计请求、0 错误、2 个缓存条目', max_width=4.6, max_height=5.0)
para('边界结论：20 次串行请求只能描述本次单机、低并发、摘录检索的开销；它不能推导系统最大并发容量，不能代表自然语言模型生成速度，也不能作为长期 SLA。p95 只有 20 条样本，位置估计会随样本和后台负载明显变化。')

heading('六、固定统计短语与唯一必交代码改动', 1)
heading('6.1 改动位置与理由', 2)
para('改动只发生在 ask_payload() 的固定短语白名单中，新增字符串“查看平台请求统计”。它仍调用同一个只读 service_stats 工具，不引入 eval、任意 SQL、文件路径或外部副作用。改动前后源码已保存为 service_before.py、service_changed.py，并生成 changes.diff。')
code_block(DIFF_TEXT)
para('运行前预期：新短语应使 tool、rows、data_version 与原 /stats 一致，仅问题文本和缓存身份变化；不支持的短语不应触发统计工具，而应回到普通检索并因证据不足拒答。实际正例返回 200、tool=service_stats、三行统计与原 /stats 完全一致；负例“查看平台请求统计明细”返回 200、refused=true、refusal_reason=insufficient_evidence、citations=[]。')
image_with_caption('12-whitelist-positive.png', '图 14  新固定短语正确触发 service_stats，统计与 /stats 一致', max_width=4.15, max_height=5.3)
image_with_caption('13-whitelist-negative.png', '图 15  未支持短语不执行统计工具，按证据不足拒答', max_width=3.1, max_height=6.75)
para('这种设计的边界很清楚：白名单把可执行动作限制为一个固定只读查询，用户不能通过自然语言提交任意数据库操作。新增短语扩大了入口，但没有扩大权限。若未来需要更多查询，应继续使用显式枚举和参数校验，而不是让模型拼接 SQL 或执行任意代码。')

heading('七、部署边界与故障恢复', 1)
heading('7.1 进程、路径与 BDP_ROOT', 2)
para('部署核验输出显示监听项为 127.0.0.1:8000，PID=38112，进程名为 python.exe，命令行是 uvicorn coursekit.service:app；工作目录为 D:/云计算与大数据处理/reference-BDP，BDP_EXPERIMENT_ID=07，/health 返回 ready。服务工作目录必须是项目根目录，否则 coursekit、data/indexes 和 data/gold 的相对路径无法同时成立。')
para('BDP_ROOT 是课程工具的数据根目录开关。原生运行默认使用项目根目录；容器运行时 Linux 内部路径是 /workspace，不能直接使用 Windows 的盘符绝对路径，因此 compose 把宿主机 data 挂载为 /workspace/data，并设置 BDP_ROOT=/workspace 让程序仍按相对路径找到同一份数据。本次没有运行 Docker，报告中不声称存在容器 ps 或容器 health 证据。')
image_with_caption('17-deployment.png', '图 16  端口监听、PID、工作目录、BDP_EXPERIMENT_ID 与 health=ready', max_width=4.7, max_height=5.1)

heading('7.2 非法 role 的 422 与恢复', 2)
para('向 /ask 发送 role=administrator，使用同一问题“学生配额是多少？”。FastAPI/Pydantic 在进入业务检索前按 Literal[public, internal] 校验请求，返回 422，错误类型为 literal_error。422 表示请求体字段不符合结构约束，不是服务崩溃，也不是模型拒答；该失败不计入正式 20 次业务测试。')
para('记录失败后继续执行健康检查和后续请求，服务仍正常返回 200，说明单次验证异常被框架隔离。若 role 是生产认证字段，仅靠 Literal 仍不够：还需要可信身份来源、令牌校验、服务端会话、授权映射和审计记录。')
image_with_caption('14-invalid-role.png', '图 17  role=administrator 被 Pydantic 以 422 literal_error 拒绝', max_width=5.0, max_height=4.3)

heading('八、六个分析题', 1)
para('1. 为什么测试 20 次串行请求不能推导系统最大并发承载量？因为 20 次只有一个客户端、一个并发请求，测到的是顺序请求的平均与分位延迟，没有覆盖并发排队、锁竞争、连接池耗尽和多副本调度。最大并发需要逐级增加并发数，观察错误率和延迟拐点，并固定硬件、数据、缓存和请求组合。')
para('2. /health 成功是否证明真实模型能生成？不能。健康检查验证进程、索引、必要文件和数据版本可读，可能完全没有加载模型权重。本实验的 generator=extractive 已经说明答案来自原文摘录。要证明生成能力，需要额外请求真实生成端点，核对输出、token 计数、模型身份和失败处理。')
para('3. role 自报与真正认证之间缺少什么环节？缺少可信身份签发、凭据或会话验证、服务端认证、角色到权限的映射、最小权限、过期与撤销、审计和跨服务信任边界。请求体里写 internal 只是客户端声明，服务端不能把它当作已验证身份。')
para('4. 数据变化时先读缓存再验版本会产生什么后果？会先返回旧答案、旧引用或旧统计，随后才发现源文件或索引已变化。这样响应已经泄露了过期事实，甚至可能把旧权限范围内的内容返回给当前调用者；正确顺序是先校验源文件、索引和统计版本，再计算 key、查缓存。')
para('5. 为什么实时统计用固定工具读取，政策问答用检索证据？统计需要确定、可重复、带版本哈希的权威数字，固定工具直接读实验四汇总，避免生成器编造或四舍五入。政策问答需要理解自然语言、召回相关规则并保留引用，所以走版本化索引和证据门控。两条路线分别服务“精确计数”和“有依据解释”。')
para('6. 容器内路径与 Windows 路径不同，程序如何仍使用同一份数据？通过挂载把宿主机目录映射到容器内的固定路径，再用 BDP_ROOT 指定容器根目录，代码只使用相对于根的 data/indexes 和 data/gold；端口映射把宿主机 127.0.0.1:8000 转发到容器服务。挂载保持字节一致，但不能把宿主绝对路径硬编码进容器。')

heading('九、局限与结论', 1)
heading('9.1 局限', 2)
para('第一，本次只在本机回环地址运行单进程服务，20 次请求为串行，不覆盖并发排队、连接池压力或多副本共享状态。第二，role 只在请求体中自报，不能当作真实认证；内部缓存的隔离证明了 key 设计，不证明生产授权链完整。第三，缓存只存在当前 Python 进程，重启会清空，多进程不共享，也不是 Redis 之类的分布式缓存。第四，A、B、C、A 序列本身不能单独区分 FIFO 与 LRU，必须结合源码删除最早插入项的行为，或使用 A、B、A、C、A 这样的区分序列。第五，本次未运行 Docker，也未选择本地模型计量，因此不提供容器部署或 token/秒数据。')
para('还需要区分健康、正确和性能三种结论：/health=ready 只说明必要运行条件满足；统计 rows_equal=True 只说明当前快照一致；p50/p95 只说明这组请求的观测值。任何一项都不能单独推出系统在真实生产负载下长期可靠。')

heading('9.2 结论', 2)
para('实验七完成了本机真实 HTTP 服务启动、健康检查、问答调用、固定统计、三处数据一致性核对、public/internal 权限对照、缓存键与容量观察、20 次请求指标、固定短语白名单改动、422 非法请求和部署状态核验。最终索引为 lexical、13 个片段，最终 20 次业务请求 errors=0、p50=13.1657 ms、p95=14.6537 ms、cache_hit_rate=0.9；这些数字只描述本次串行摘录服务。')
para('本次最有价值的结论不是某一个毫秒数，而是每条结果都能回到输入身份、数据版本和运行证据：统计来自实验四快照，规则答案来自实验五索引，缓存身份包含角色与版本，健康与性能各有独立边界。')
image_with_caption('18-final-identity.png', '图 18  实验七最终身份记录：学号 2410311411、实验号 07 与 run_id', max_width=4.75, max_height=3.1)

heading('十、代码仓库', 1)
para('实验一至实验七的代码与报告已提交到以下仓库；实验七的完整运行截图已直接嵌入本报告：', first_line=False)
para(REPO, bold=True, first_line=False)
para('报告正文学号：2410311411　　实验/项目号：07', bold=True, first_line=False)

section = doc.sections[0]
footer_paragraph = section.footer.paragraphs[0]
footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer_paragraph.add_run('学号 2410311411　|　实验七　数据服务部署与可观测性')
set_run_font(run, '宋体', 8.5)

force_black(doc.paragraphs)
for table_obj in doc.tables:
    for row_obj in table_obj.rows:
        for cell_obj in row_obj.cells:
            force_black(cell_obj.paragraphs)
for section_obj in doc.sections:
    for story in (
        section_obj.header, section_obj.footer, section_obj.first_page_header,
        section_obj.first_page_footer, section_obj.even_page_header,
        section_obj.even_page_footer,
    ):
        force_black(story.paragraphs)
        for table_obj in story.tables:
            for row_obj in table_obj.rows:
                for cell_obj in row_obj.cells:
                    force_black(cell_obj.paragraphs)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUTPUT))
print(OUTPUT.resolve())
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables), 'images', len(list(IMAGES.glob('*.png'))))
