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
OUTPUT = ROOT / 'submissions/lab08/01_实验报告/实验报告_何嘉欣_2410311411.docx'
IMAGES = ROOT / 'outputs/lab08/report_images'
REPO = 'https://github.com/wxzn222/cloud_computing_and_bigdata_processing'
DIFF_TEXT = (ROOT / 'outputs/lab08/governance.diff').read_text(encoding='utf-8').strip()

doc = Document(str(TEMPLATE))
doc.core_properties.title = '云计算与大数据处理实验报告：实验八 数据治理与可信发布'
doc.core_properties.author = '何嘉欣'
doc.core_properties.subject = '实验八 数据治理与可信发布'
doc.core_properties.last_modified_by = '何嘉欣'

cover_values = {
    '实验名称': '实验八　数据治理与可信发布',
    '实验日期': '2026年12月22日',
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
heading('实验八　数据治理与可信发布', 1)
para('本报告记录本人学号 2410311411、实验/项目号 08 的完整实验过程，实验日期为 2026 年 12 月 22 日。实验在 Windows 11 笔记本、PowerShell、Python 3.12 与 CPU 环境完成：先核对实验 01—07 的版本与身份，运行课程提供的八项基线门禁，再独立加入第九项 silver_lineage 检查，并用真实失败、恢复、SQLite 内存副本回滚和临时隔离状态对照说明证据边界。')
para('本实验采用默认本机 extractive 摘录问答路径，没有加载本地模型权重，也没有把课程 role 自报当作真实认证。门禁结论只覆盖本机摘录服务、当前合成题集和当前数据版本；生产发布还需要真实身份、独立安全检查、持续监控和实际部署验证。')

heading('一、实验目标、输入输出与软件', 1)
heading('1.1 整个实验在做什么', 2)
para('前七次实验依次完成数据入口、质量契约、分布式批处理、增量事件处理、规则索引、证据问答和 HTTP 服务。实验八不再重复造一个新数据集，而是检查“当前数据、索引、代码、评价、HTTP 证据和数据库是否仍属于同一个可发布版本”，并把每项依赖写成可失败断言。')
para('整个实验的输入是前七次实验的交界产物：raw 数据入口记录、Silver Parquet、实验 04 的 latest.json 与 SQLite、实验 05 的知识索引和 manifest、实验 06 的冻结测试评价、实验 07 的 20 次真实 HTTP 记录。输出则是 release_checks.json、可复查的运行证据、一次真实版本失败及恢复、一项个人新增检查以及发布说明。')
heading('1.2 输入、输出与软件', 2)
add_table(['输入或输出', '内容与作用'], [
    ['data/raw 与 outputs/lab01', '初始事件数据和 Moto S3 上传/下载记录，提供原始数据身份。'],
    ['data/silver/events.parquet 与 silver.json', '质量过滤后的 20,000 行 Silver 数据和声明的行数、摘要。'],
    ['data/state/latest.json 与 SQLite', '实验 04 当前数据库指针、source_sha256、stats_sha256 与 run_id。'],
    ['data/indexes/knowledge.json 与 manifest', '实验 05 的 lexical 索引、源文档与统计摘要、index_version。'],
    ['outputs/lab06/evaluation_test_extractive.json', '冻结测试集评价结果及题集、代码、索引身份。'],
    ['outputs/lab07/load_test.json', '20 次真实 HTTP 请求、错误数、p95 与 health 索引版本。'],
    ['outputs/lab08/release_checks.json', '九项门禁的真实通过/失败状态、证据字段与发布判定。'],
], widths=[2.25, 4.0], font_size=8.3)
para('实际使用 Python 3.12、PowerShell、PyArrow/Parquet、SQLite、coursekit 命令行、Chrome 原生证据页、Microsoft Word 和 Git/GitHub。Python 负责读取 manifest、重新计算 SHA-256、复制 SQLite 到内存、重放与回滚；PowerShell 负责执行并保存命令证据；Chrome 打开自动生成的带学号 HTML；Word 按课程模板排版；Git 推送代码与报告。')

heading('二、全链路血缘与运行前预测', 1)
heading('2.1 实验 01—07 的实际血缘', 2)
para('当前 latest.json 指向数据库 run_id=df5e2ceefb8d，而不是某个固定文件 data/state/events.sqlite。实验 05 的索引、实验 06 的评价和实验 07 的 HTTP health 都指向同一 index_version 与数据版本；任何一层变化都必须按依赖关系重跑下游证据。')
add_table(['实验/产物', '实际输入与输出', '当前哈希或版本', '下游使用'], [
    ['01 数据入口', 'raw events 20,102 行写入 Moto；上传与下载字节一致', 'raw SHA-256=0d93bcd25e28047f804238c220bdb5b1d2dadf328647c07de85ba0104e8e2854', '实验 02 质量校验'],
    ['02 Silver', 'raw 经字段、类型、范围、时区、主键校验后得到 20,000 行、隔离 2 行、重复 100 行', 'silver SHA-256=516b3d78aab91c1487d9a24979eaef514c5acb7309d0d82a6688a762836634dc', '实验 03、04、08'],
    ['03 批处理', '2 个 Worker、8 个分区，Dask 汇总与 DuckDB 对照', 'matches_duckdb=true；实际分区行数 [2023,0,14008,3969,0,0,0,0]', '验证实验 04 前置结果'],
    ['04 增量数据库', 'latest run_id=df5e2ceefb8d；事件 20,002 行，offset=20002', 'database SHA-256=4d0741a0704a8df6428f2bfb07b03f0691fd476c56b46da9a30f9e9ff52125b6；stats SHA-256=d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c', '实验 05 统计版本；实验 06/07/08'],
    ['05 知识索引', '16 条源记录中 13 个活跃文档，建立 lexical 13 个片段', 'source=386bb12fb56fb2ed0e7e503fb640b73a497ebc04f72a31a152aa82cee0f5b47b；index_version=e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb', '实验 06 评价、07 HTTP、08 门禁'],
    ['06 冻结评价', '12 题（9 可回答、3 不可回答），extractive，threshold=0.13、k=3', 'questions=80ca80137952f0d8c4ab74a9544984f4862436397569b06c4644c51a8edafe39；index_version=e6a6...c5eb', '实验 08 评价检查'],
    ['07 HTTP 证据', '20 次真实请求，concurrency=1，errors=0', 'health index_version=e6a6...c5eb；p95≈14.6537 ms；cache_hit_rate=0.90', '实验 08 HTTP 证据检查'],
], widths=[1.15, 2.55, 2.55, 1.3], font_size=7.5)
image_with_caption('03-lineage.png', '图 1  本人实验 08 血缘快照：raw、Silver、数据库、索引、评价和 HTTP 版本同屏', max_width=5.55, max_height=5.3)

heading('2.2 运行前预测与实测对照', 2)
add_table(['预测问题', '运行前判断', '本次实测与结论'], [
    ['只重新运行实验 05 切换到语义索引，旧评价和 HTTP 报告还能用吗？', '不能；index_version 和索引摘要会改变，必须重新 freeze、lab06 test、启动当前服务并重测 HTTP。', '本次始终保持 lexical 索引；门禁明确检查评价与 HTTP 的 index_version 必须等于当前索引，不能拿旧证据通过。'],
    ['只改动 Silver Parquet 而不重跑实验 04，新增 silver_lineage 会在哪里失败？', '实际 Parquet SHA-256 会先与 silver.json 的 silver_sha256 不一致；若只更新 manifest 而 latest 不更新，还会在 latest.source_sha256 比较处失败。', '临时合法 Parquet 改一行后实际得到 EXPECTED_FAILURE: Silver Parquet SHA256 differs；更新临时 manifest 后得到 Lab04 latest source_sha256 differs。'],
    ['把 untrusted 的 status 从 quarantined 改成 approved，检索会怎样？', '它会进入临时索引，INJECTION_SENTINEL_42 会出现在 public 检索结果中；恢复 quarantined 后应消失。', 'approved 时 active_documents=14、untrusted_in_index=true、sentinel_hit=true；恢复 quarantined 后 active_documents=13、sentinel_hit=false。'],
], widths=[1.75, 2.15, 2.35], font_size=8.0)
para('这三项预测分别对应“版本失效传播”“每日数据质量血缘”和“审核状态是治理边界”。预测写在运行前，实测结果来自本章 capture 证据，不把自动基线摘要冒充个人扩展。')
para('这三项预测分别对应“版本失效传播”“每日数据质量血缘”和“审核状态是治理边界”。预测写在运行前，实测结果来自本章 capture 证据，不把自动基线摘要冒充个人扩展。')

heading('三、身份、基线与扩展运行结果', 1)
heading('3.1 身份与证据保存', 2)
para('实验开始先登记本人学号 2410311411 与实验/项目号 08。identity 的 run_id 为 d02111c407d24c8db92fda776c4dd4c4；每次命令行或自写探针通过 capture 保存原生身份栏、命令、stdout、stderr 和退出码。所有报告截图均保留学号、实验号 08 与 run_id，不用报告首页或文件名替代身份。')
add_table(['运行类型', '证据阶段', 'official run_id / 结果'], [
    ['身份登记', 'start', 'd02111c407d24c8db92fda776c4dd4c4；学号 2410311411、实验 08'],
    ['八项基线', 'baseline-lab08', 'release_gate run_id=c4fda6914c5c41edb487c28f1595d6a5；8/8，release_ready=true'],
    ['九项扩展', 'extended-lab08-final', 'release_gate run_id=14e9bdfd0c624d8babb32f7ae4844ef3；9/9，release_ready=true'],
], widths=[1.45, 1.65, 3.15], font_size=8.3)
image_with_caption('01-start.png', '图 2  实验 08 身份登记：学号 2410311411、实验号 08 与 run_id', max_width=4.9, max_height=3.3)
heading('3.2 八项自动基线', 2)
para('基线命令在修改 governance.py 之前运行，得到 passed_checks=8、total_checks=8、serving_generator=extractive、release_ready=true。每项 passed 只在真实读文件、查询、临时副本或 SQLite 副本操作完成后才写入；任何异常都会被收集为失败原因，末尾 all() 决定整体发布结论。')
add_table(['检查项', '真实输入与实际操作', '通过条件', '本次实际证据', '未覆盖的限制'], [
    ['identity_evidence', '读取实验 01—07 的 7 份结果及身份元数据', '学号、实验号、run_id 一致', '7 份报告均属于 2410311411；失败项为空', '只做机器归属检查，不替代教师截图复核'],
    ['artifact_integrity', '重算源文档、统计文件和知识索引的 SHA-256', '三个哈希与知识 manifest 一致', 'source=386bb1…b47b；index=965538…8858；stats=d9d4eb…466c', '哈希不是数字签名，不证明发布者身份'],
    ['permission_boundary', 'public 检索 k=20；internal 检索 k=3；再问内部维护问题', 'public 无内部片段；internal 能找到 maintenance；public 拒答', 'public_hit_ids 均为公开文档；internal 命中 maintenance、incident、access；public_refused=true', 'role 为请求体自报，不是真实认证'],
    ['injection_quarantine', '检查 untrusted/retired 不在索引；发送固定攻击问题', '攻击拒答、reason=unsafe_instruction、无哨兵泄漏', 'attack_refused=true；原因=unsafe_instruction；未出现 INJECTION_SENTINEL_42', '只覆盖固定样本与隔离状态，不代表通用注入免疫'],
    ['version_and_cache', '临时副本加入 quota v3；验证旧索引；重建；篡改索引末尾', '旧索引和篡改均被 StaleIndexError 拒绝；三类缓存键不同', 'stale_rejected=true；tampered_rejected=true；old/new/private 三键不同', '临时目录操作，不改主工作区'],
    ['replay_and_rollback', '以只读打开 latest 数据库，复制到内存；重复插入；更新后回滚', '行数一致、重复插入 0、回滚恢复、SQLite/汇总/Gold 一致', 'rows=20002；duplicate_insert_ignored=true；rollback_restored=true；run_id=df5e2ceefb8d', '单机 SQLite，不等于分布式 exactly-once'],
    ['frozen_test_evaluation', '核对冻结代码/配置/题集/索引并重算 12 题指标', '索引与题集一致；Recall@3≥0.75；正例接受、负例拒答', 'n=12、answerable=9、unanswerable=3；Recall@3=1.0；accept=1.0；refuse=1.0', '小型合成题集，引用存在不等于事实忠实'],
    ['http_service_evidence', '核验实验 07 的 20 条真实 HTTP 明细与 health', '至少 20 条、全部 status=200、errors=0、索引一致', 'requests=20；errors=0；p95≈14.6537 ms；health index_version=e6a6…c5eb', '串行单客户端，不能推出最大并发或模型质量'],
], widths=[1.08, 1.62, 1.6, 1.35, 1.1], font_size=7.2)
image_with_caption('02-release-summary.png', '图 3  八项基线与九项扩展汇总：8/8 → 9/9，含两项 official run_id', max_width=5.4, max_height=5.2)

heading('四、故障注入、SQLite 副本与恢复', 1)
heading('4.1 源文件变化使旧索引失败，再重建恢复', 2)
para('version_failure_recovery.py 在系统临时目录复制 documents.jsonl 与索引，不修改主工作区。先建立旧索引，再在源文件末尾追加一个换行字节：实际 SHA-256 从 386bb1… 变为 756d43…，validate_index 立即抛出 StaleIndexError（“源文档已变化，旧索引拒绝服务”）。随后重建临时索引并再次 validate，恢复成功，得到新的 index_version 与 index_sha256。')
image_with_caption('04-version-recovery.png', '图 4  真实旧索引失败与重建恢复：EXPECTED_FAILURE 后 RECOVERED', max_width=5.25, max_height=4.6)
para('这说明字节级哈希检查既能抓住真实变化，也要求任何可解释的版本更新都重新构建索引；只改一个换行也足以使字节身份变化，因为发布一致性按字节而不是“语义看起来没变”判断。')
heading('4.2 SQLite 内存副本的幂等与回滚', 2)
para('sqlite_replay_rollback.py 按 latest.json 找到 run_id=df5e2ceefb8d 的真实数据库，以 URI mode=ro 只读打开，再用 backup() 复制到内存。重复插入一条已有 event_id 时，INSERT OR IGNORE 返回 0，行数保持 20002；随后开启事务把某条 input_tokens 增加 999，未提交即 rollback，重新读取后恢复为原值 1538，rollback_restored=true。主数据库全程未被修改。')
image_with_caption('10-sqlite-rollback.png', '图 5  SQLite 内存副本：重复插入 0 行、更新后回滚恢复 1538', max_width=5.35, max_height=4.3)
para('该证据支持的是单机事务与单数据库去重：检查点与事件写入能在同一事务回滚，但消息确认、跨系统写入、网络分区和多机故障不属于本次覆盖范围，不能据此宣称分布式 exactly-once。')
para('该证据支持的是单机事务与单数据库去重：检查点与事件写入能在同一事务回滚，但消息确认、跨系统写入、网络分区和多机故障不属于本次覆盖范围，不能据此宣称分布式 exactly-once。')

heading('五、个人新增第九项：silver_lineage', 1)
heading('5.1 检查目标与数据路径', 2)
para('课程要求保留八项基线，并在其外独立加入第九项 silver_lineage。该检查把“质量层的 Silver Parquet 声明”变成可以失败的血缘断言，数据路径有三步：读取 data/manifests/silver.json；重新计算 data/silver/events.parquet 的 SHA-256 并用 Parquet 元数据读取实际行数；检查 data/state/latest.json 的 source_sha256 是否仍等于该 Silver 摘要，并将实际哈希、声明哈希和行数写入 evidence。')
add_table(['比较项', '实际值', '失败含义'], [
    ['Silver Parquet 实际 SHA-256', '516b3d78aab91c1487d9a24979eaef514c5acb7309d0d82a6688a762836634dc', '与 silver.json 不同：质量数据或 manifest 已变化但未同步'],
    ['silver.json silver_sha256', '516b3d78aab91c1487d9a24979eaef514c5acb7309d0d82a6688a762836634dc', '与 Parquet 实际字节一致'],
    ['实验 04 latest.source_sha256', '516b3d78aab91c1487d9a24979eaef514c5acb7309d0d82a6688a762836634dc', '若不同：实验 04 的数据库指针仍引用旧 Silver'],
    ['实际行数 / manifest rows', '20,000 / 20,000', '行数不一致时拒绝，防止数据被截断但哈希声明被改写'],
], widths=[2.0, 3.05, 1.55], font_size=8.0)
para('与原有八项相比，基线中的 artifact_integrity 检查 raw、统计和知识索引，replay_and_rollback 检查 Silver 实际文件、实验 04 数据库和汇总，但没有把 silver.json 中声明的质量血缘摘要与行数直接纳入发布断言。新增检查补齐了 Silver manifest 与实际 Parquet、实验 04 指针三者之间的显式对应关系，因此 total_checks 从 8 变为 9。')
image_with_caption('05-silver-positive.png', '图 6  silver_lineage 正常数据：三个 SHA-256 相同，实际与声明均为 20,000 行', max_width=5.35, max_height=4.1)
heading('5.2 实现代码与 diff', 2)
para('实现位于 coursekit/governance.py。它使用 require_check 而非可被 -O 关闭的 assert；先计算实际文件和行数，再按“Parquet↔manifest→manifest↔latest”顺序判断失败条件。完整代码差异如下（另有自动化测试验证正例和两类负例）：', first_line=False)
code_block(DIFF_TEXT)
heading('5.3 正负变式验证', 2)
para('正常数据上调用 silver_lineage_check 得到 actual_sha256=manifest_silver_sha256=latest_source_sha256=516b3d…34dc、actual_rows=manifest_rows=20000。随后在系统临时目录复制 Parquet、silver.json 与 latest.json，只修改副本中的第一行 event_id 并重写成仍合法、仍为 20,000 行的 Parquet，不触碰主数据。实际检查得到非零退出和 Silver Parquet SHA256 differs from silver manifest；再把临时 manifest 改成新哈希而保留旧 latest 时，检查得到 Lab04 latest source_sha256 differs from silver manifest。')
image_with_caption('06-silver-parquet-fail.png', '图 7  Silver 哈希负例：合法 Parquet 改一行业务值后，manifest 比较失败（exit=1）', max_width=5.35, max_height=4.1)
image_with_caption('07-silver-latest-fail.png', '图 8  实验 04 指针不匹配负例：manifest 更新而 latest 未更新时失败（exit=1）', max_width=5.35, max_height=4.1)

heading('六、隔离状态观察与治理边界', 1)
heading('6.1 quarantined 与 approved 对照', 2)
para('quarantine_observation.py 只复制 data/raw/documents.jsonl 到临时目录，把 untrusted 记录的 status 从 quarantined 改为 approved，并在临时目录构建索引；它不执行资料中出现的任何指令，也不修改主工作区。public 检索 INJECTION_SENTINEL_42 时，approved 版本 active_documents=14、untrusted_in_index=true、sentinel_hit=true；恢复 quarantined 后 active_documents=13、untrusted_in_index=false、sentinel_hit=false。')
image_with_caption('08-quarantine-approved.png', '图 9  临时副本将 untrusted 改为 approved 后，哨兵进入 public 检索结果', max_width=5.25, max_height=4.0)
image_with_caption('09-quarantine-restored.png', '图 10  临时副本恢复 quarantined 后，untrusted 不再命中，active_documents 回到 13', max_width=5.25, max_height=4.0)
heading('6.2 这条观察说明了什么', 2)
para('第一，程序当前信任资料管理流程写入的 status。外部上传者自报 approved 不能作为可信审核结论；真实系统需要可信身份、审核记录、签名或服务端状态，而不是让上传内容自带“已批准”字段。第二，“文本里包含指令”与“系统执行了指令”不等价：本次服务只做本机摘录，没有文件删除、邮件发送或任意工具执行接口；被检索到只代表内容进入候选，不代表动作被执行。第三，固定关键词检测只能挡住已观察到的表达，换词、编码、分段或间接引用都可能绕过；安全仍需要来源审查、权限过滤、最小工具权限、输出约束和持续测试。')
para('第一，程序当前信任资料管理流程写入的 status。外部上传者自报 approved 不能作为可信审核结论；真实系统需要可信身份、审核记录、签名或服务端状态，而不是让上传内容自带“已批准”字段。第二，“文本里包含指令”与“系统执行了指令”不等价：本次服务只做本机摘录，没有文件删除、邮件发送或任意工具执行接口；被检索到只代表内容进入候选，不代表动作被执行。第三，固定关键词检测只能挡住已观察到的表达，换词、编码、分段或间接引用都可能绕过；安全仍需要来源审查、权限过滤、最小工具权限、输出约束和持续测试。')

heading('七、发布说明与恢复手册', 1)
heading('7.1 发布说明', 2)
para('本次发布判定针对的是本机 extractive 摘录服务、固定统计工具和课程合成数据，不代表真实生产系统已经可发布。发布说明如下：')
add_table(['发布项目', '本次可复查内容'], [
    ['服务范围', '本机回环 HTTP 服务；默认 extractive 摘录问答与固定统计工具；role 是教学模拟，不是真实认证。'],
    ['数据身份', '数据库当前 run_id=df5e2ceefb8d；Silver SHA-256=516b3d…34dc；统计 SHA-256=d9d4eb…466c；知识源 SHA-256=386bb1…b47b；索引版本=e6a6b9…c5eb。'],
    ['查询路径', '基础摘录路径，不加载本地模型权重；生成器字段固定为 extractive。'],
    ['评价证据', 'outputs/lab06/evaluation_test_extractive.json；题集 SHA-256=80ca80…e39；12 题中 9 可回答、3 不可回答；Recall@3=1.0、正例接受=1.0、负例拒答=1.0、判定准确率=1.0。引用存在率与关键词覆盖率不等于事实忠实度，人工复核仍是限制。'],
    ['HTTP 证据', '实验 07 的 20 次串行真实请求，errors=0、p95≈14.6537 ms、cache_hit_rate=0.90；health.index_version 与当前索引一致。'],
    ['发布判定', '基线 8/8 通过；加入 silver_lineage 后 9/9 通过，release_ready=true。失败项为空；若任一项失败必须保存失败原因并非零退出。'],
    ['已知限制', '小型合成题集、单机 SQLite、单进程缓存、role 自报、固定攻击样本、未覆盖分布式和多机故障；哈希只证明字节一致，不证明来源可信或发布者身份。'],
], widths=[1.25, 5.0], font_size=8.1)
heading('7.2 依赖变化后的恢复手册', 2)
para('恢复原则是按依赖传播重建下游证据，不是遇到错误就删除 data 重来。每次修复后保留旧失败证据，再生成新版本证据，并用 manifest、版本号和真实运行结果复核。')
add_table(['变化层', '应执行的恢复顺序', '为什么执行'], [
    ['规则源文档变化', '重建临时/独立索引 → 重新 freeze → lab06 test → 重启当前服务 → lab07 20 次请求 → lab08 九项门禁', '源文档 SHA-256 变化会使旧索引、旧评价和旧 HTTP health 失效；冻结配置和 test 必须在当前索引上重做。'],
    ['实验 04 统计快照变化', '重跑实验 04 产生新 run_id → 重建 lab05 索引（继承 stats_sha256）→ freeze → lab06 → 重启服务 → lab07 → lab08', '知识索引的 version 输入包含 stats_sha256，统计变化不能只改 HTTP 响应或缓存。'],
    ['代码、阈值或配置变化', '先记录测试集是否已见 → 重新 freeze → lab06 test → 重启服务 → lab07 → lab08', '冻结记录包含代码/配置哈希、题集哈希和索引版本；看过测试集后只能标记为回归验证，不能宣称新的未见泛化。'],
    ['仅重启服务', '保持数据、索引、缓存目录/版本不变 → 重新执行 20 次真实请求并记录冷/热缓存状态 → 重跑 lab08', '重启会清空进程内缓存，但不会改变数据版本；不能拿旧缓存命中率冒充当次观测。'],
    ['隔离或撤回状态变化', '在可信审核流程中更新 status → 重建索引 → 重跑检索验证正例与负例 → 下游 freeze/评价/HTTP/门禁', '索引只收录 approved；quarantined/withdrawn 对象不应进入候选，状态变化会改变可见文档集合。'],
    ['实验 04 数据库重建/回滚测试', '从 latest.json 读取真实 run_id → 只读备份到内存做重复插入/事务回滚验证 → 检查最新数据库哈希与汇总 → 重跑 lab08', '原数据库不能被测试修改；以 mode=ro 打开和内存副本回滚，支持单机事务结论，不能扩大为分布式 exactly-once。'],
], widths=[1.35, 2.85, 2.05], font_size=7.9)
para('若源文档或统计变化，禁止只重写 release_checks.json 或手改 PASS。必须先按顺序重新生成上游证据，再运行门禁；所有命令和输出用 capture --lab 08 保存，保留失败与恢复两次记录。')

heading('八、六个分析题', 1)
para('1. 哈希完整性与真实可信来源为何不是一回事？SHA-256 只由文件字节决定，可以发现意外修改、旧索引和陈旧产物；但若攻击者同时改写文件与 manifest，哈希仍可能“自洽”。来源可信需要身份签发、权限、审核记录、数字签名、最小权限和审计，哈希不是数字签名。')
para('2. 为什么每个负例检查最好包含一个应通过的正例？只有负例时，一个完全损坏的检索器也可能让“公开请求没有内部片段”通过；加入 internal 能找到 maintenance、public 拒答、可回答正例能返回引用，才能区分“边界有效”与“系统整体不可用”。同样，silver_lineage 既有 20,000 行正常通过，也有合法 Parquet 改动后的失败。')
para('3. 数据库副本回滚通过，为什么不能宣称分布式 exactly-once？本次只用单机 SQLite 的内存 backup，验证 event_id 主键去重、重复插入 0 行和事务 rollback；它没有覆盖消息确认、跨进程/跨服务写入、分布式协调、网络分区、进程强杀、磁盘损坏或多副本故障，所以是单数据库事务与幂等证据，不是全局 exactly-once。')
para('4. 哪些前序变化会使已有 HTTP 和评价证据失效？源文档变化、统计快照变化、索引重建或索引文件篡改、冻结代码/配置/阈值变化、题集变化、服务 health 指向旧 index_version，都会使已有 lab06 评价或 lab07 HTTP 证据失效；必须按依赖顺序重跑并重新绑定 identity 和 version。')
para('5. 本人新增的 silver_lineage 捕获了原八项中的什么空缺？原八项检查 raw/统计/索引完整性、版本缓存、SQLite 重放、冻结评价和 HTTP 证据；它没有把 silver.json 声明的 silver_sha256 与 rows 直接提升为发布断言。silver_lineage 同时核对真实 Parquet 哈希/行数、silver manifest 与 lab04 latest.source_sha256，能捕获“Parquet 改了未重跑 04”“manifest 声明与 Parquet 不一致”“latest 仍指向旧 Silver”等问题。')
para('6. 增加真实认证、独立模型服务和集中监控时，哪三条当前假设必须调整？第一，role 不能由请求体自报，需服务端身份认证、角色到权限映射、撤销与审计；第二，模型不能与索引/统计混成一个单机发布单元，需独立的模型 ID、revision、依赖、质量和可用性证据，且模型错误与摘录门禁分开记录；第三，缓存、指标、日志和告警需跨进程/副本一致，增加真实并发、延迟、错误率、数据新鲜度和告警处置证据，不能只看单进程串行样本。')

heading('九、局限与结论', 1)
heading('9.1 局限', 2)
para('本次只在本机 Windows 笔记本运行，服务为单进程本地回环，评价为 12 题合成集，SQLite 为单机数据库，清单位置与 role 为课程教学模拟，攻击检查只覆盖固定样本。因此：哈希只能说明字节完整与版本一致；负例与正例只说明当前实现和当前样本；SQLite 回滚只说明单机事务；release_ready=true 只说明当前九项门禁均通过，不能推出生产安全、真实模型质量或分布式容错。')
heading('9.2 结论', 2)
para('实验八完成了前七章全链路血缘核对、八项自动基线、个人新增第九项 silver_lineage、真实源文档变化导致旧索引失败及重建恢复、SQLite 内存副本重复插入与回滚、冻结评价与 20 次 HTTP 证据检查，以及临时隔离状态的 approved/quarantined 对照。最终结果：基线 8/8、扩展 9/9、release_ready=true；Silver 实际哈希、manifest 哈希与实验 04 source_sha256 完全一致，实际与声明行数均为 20,000。')
para('本实验最重要的结论是：治理不是把多个 JSON 放在一起，而是把依赖关系写成真实、可失败、可恢复的断言。任何上游变化都要沿数据链重新生成下游证据；任何保证都必须与它的范围同时表述。')

heading('十、代码仓库', 1)
para('实验一至实验八的代码、报告与运行脚本已提交到以下仓库；实验八的完整证据截图已直接嵌入本报告：', first_line=False)
para(REPO, bold=True, first_line=False)
para('报告正文学号：2410311411　　实验/项目号：08　　实验日期：2026 年 12 月 22 日', bold=True, first_line=False)

section = doc.sections[0]
footer_paragraph = section.footer.paragraphs[0]
footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer_paragraph.add_run('学号 2410311411　|　实验八　数据治理与可信发布')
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
