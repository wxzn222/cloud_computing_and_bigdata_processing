from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path.cwd()
TEMPLATE = Path(r'C:\Users\15971\Downloads\云计算与大数据处理_实验报告模版.docx')
OUTPUT = ROOT / 'submissions/lab05/01_实验报告/实验报告_何嘉欣_2410311411.docx'

doc = Document(str(TEMPLATE))
doc.core_properties.title = '云计算与大数据处理实验报告：实验五 规则文档整理与可解释检索'
doc.core_properties.author = '何嘉欣'
doc.core_properties.subject = '实验五 规则文档整理与可解释检索'

cover_values = {
    '实验名称': '实验五　规则文档整理与可解释检索',
    '实验日期': '2026年11月28日',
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
normal.paragraph_format.line_spacing = 1.4
normal.paragraph_format.space_after = Pt(4)


def set_run_font(run, name='宋体', size=10.5, bold=False):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def para(text='', bold=False, size=10.5, align=None, name='宋体', space_after=4, first_line=True):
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
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 8)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    set_run_font(run, '黑体', {1: 16, 2: 13, 3: 11.5}[level], True)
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
        shd, 'w:noWrap', 'w:tcMar', 'w:textDirection', 'w:tcFitText', 'w:vAlign', 'w:hideMark'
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


def add_table(headers, rows, widths=None, font_size=8.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Normal Table'
    set_table_borders(table)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    for index, text in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = ''
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(str(text))
        set_run_font(run, '黑体', font_size, True)
        shade(cell, 'D9E2F3')
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].text = ''
            paragraph = cells[index].paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(str(value))
            set_run_font(run, '宋体', font_size)
            cells[index].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for index, width in enumerate(widths):
            table.columns[index].width = Inches(width)
        for row in table.rows:
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def code_block(text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.right_indent = Inches(0.15)
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(5)
    paragraph.paragraph_format.line_spacing = 1.0
    lines = text.splitlines()
    for index, line in enumerate(lines):
        run = paragraph.add_run(line)
        set_run_font(run, 'Consolas', 8.2)
        if index < len(lines) - 1:
            run.add_break()


def image_with_caption(filename, caption, width=5.8):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.keep_with_next = True
    paragraph.add_run().add_picture(
        str(ROOT / 'submissions/lab05/evidence/截图' / filename), width=Inches(width)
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


heading('实验五　规则文档整理与可解释检索', 1)
para('本报告记录本人学号 2410311411、实验/项目号 05 的完整实验过程。本实验把前四次实验形成的结构化统计与带版本、权限和审核状态的虚构服务规则连接起来：统计问题查询实验四生成的实时汇总，规则问题从文档中检索带来源的片段。最终输出不是一段无法核对的自然语言，而是可追踪的索引、Top-K 结果、文档版本、字符偏移、权限判断和运行证据。')

heading('一、实验目的与场景', 1)
para('整个实验的任务可以概括为：先确认哪些规则文档仍有效，再把有效文档切成可定位的片段，建立词法索引，按照调用者权限过滤候选，最后返回带 doc_id、version、chunk_id 和分数的证据。实验四的统计快照与规则正文走不同数据路径，但两者的 SHA-256 都进入索引身份，避免把“统计数字”和“规则说明”混成同一种数据。')
para('本章提供词法检索基础路径与固定 BGE 本地语义检索路径，评分标准明确两条路径同分。本人选择词法基础路径，采用 TF-IDF 余弦检索完成必做任务，并以 BM25 与 RRF 的实际输出作补充观察；不下载本地模型，也不把词法向量误称为神经语义嵌入。')
for text in [
    '读取 16 条带 doc_id、version、status、visibility 的规则记录，选择每份文档的最新有效版本。',
    '排除已撤回和待隔离记录，保留 public 与 internal 两种可见性。',
    '按 160 字符窗口、32 字符重叠切分正文，保留原文起止偏移和来源身份。',
    '构建字符二元组 TF-IDF 索引，解释 Top-K 命中、分数量纲与来源。',
    '补全未知 visibility 的 fail-closed 过滤，并用正常正例与未知标签负例验证。',
    '制造源文档变化导致旧索引失效的故障，保留错误并按数据依赖重建。',
    '用两条自拟问题比较成功命中与同义改写失败，明确词法检索边界。',
]:
    bullet(text)

heading('二、实验环境与输入输出', 1)
add_table(['项目', '实测值'], [
    ['操作系统', 'Windows 11 家庭版 中文版，64 位，版本 10.0.26200'],
    ['处理器', 'AMD Ryzen 7 8845H，8 核 16 逻辑处理器'],
    ['Python', '3.12.13，64 位'],
    ['SQLite', '3.50.4（用于承接实验四数据库状态）'],
    ['项目路径', r'D:\云计算与大数据处理\reference-BDP'],
    ['项目解释器', r'D:\云计算与大数据处理\reference-BDP\.venv\Scripts\python.exe'],
    ['规则文档', 'data/raw/documents.jsonl，16 条记录'],
    ['规则文档 SHA-256', '386bb12fb56fb2ed0e7e503fb640b73a497ebc04f72a31a152aa82cee0f5b47b'],
    ['实验四统计快照', 'data/gold/realtime_service.json，20,002 条请求'],
    ['统计快照 SHA-256', 'd9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c'],
], widths=[1.55, 4.75], font_size=8.4)
add_table(['输入或输出', '作用'], [
    ['documents.jsonl', '规则正文、版本、权限、审核状态和更新时间。'],
    ['realtime_service.json', '实验四实时汇总；其哈希进入索引血缘。'],
    ['knowledge.json', '有效文档片段、词表、IDF、词法向量和索引身份。'],
    ['knowledge.manifest.json', '索引文件哈希、源文档哈希、统计哈希和 index_version。'],
    ['retrieval.json', '两种模式的检索对照与实际 Top-K 结果。'],
    ['capture JSON/HTML', '保存命令、stdout、stderr、退出状态、学号、实验号和 run_id。'],
], widths=[1.6, 4.7], font_size=8.5)
para('本次索引实际生成 13 个片段，索引模式为 lexical，模型身份为 character-bigram-tfidf / coursekit-v1。这里的“向量”是词项频次与 IDF 构成的稀疏词法向量，不是 BGE 或其他神经网络的稠密语义嵌入。')
image_with_caption('01-environment.png', '图 1  实验五 Python 环境与解释器路径（含学号、实验号 05、run_id）', width=5.7)

heading('三、版本、状态与权限的判断规则', 1)
para('doc_id 表示规则主题，version 表示同一主题的修订号，status 表示审核状态，visibility 表示可见范围。status 与 visibility 是两个不同维度：withdrawn 表示公告已撤回，quarantined 表示资料暂不能进入问答索引；internal 则表示资料可进入索引，但只能在内部角色查询时使用。')
para('版本选择必须先按 doc_id 找到最大 version，再过滤审核状态。若先过滤再选版本，当较新的 v2 处于 withdrawn 时，v1 就可能被错误恢复为现行规则。原始 16 条记录中，quota 有 v1 与 v2 两条，合并后减少 1 条；retired 为 withdrawn，untrusted 为 quarantined，各排除 1 条。因此有效文档数为 16 - 1 - 1 - 1 = 13。')
code_block('latest[doc_id] = max(rows_in_same_doc, key=version)\nactive = [row for row in latest\n          if row.get(status, approved) == approved]')
para('运行 probe-02 得到 raw=16、active=13。quota 只保留 v2；retired 与 untrusted 不在有效清单中；maintenance 和 incident 保留 internal 标签。13 份有效文档全部按实际正文长度生成 13 个片段，因为本课每条规则正文都短于默认 160 字符窗口。')
add_table(['doc_id', '版本', '可见性', 'doc_id', '版本', '可见性'], [
    ['access', '1', 'public', 'maintenance', '1', 'internal'],
    ['budget', '1', 'public', 'incident', '1', 'internal'],
    ['cache', '1', 'public', 'queue', '1', 'public'],
    ['citation', '1', 'public', 'quota', '2', 'public'],
    ['release', '1', 'public', 'retention', '1', 'public'],
    ['storage', '1', 'public', 'stream', '1', 'public'],
    ['upload', '1', 'public', '', '', ''],
], widths=[1.05, 0.65, 0.9, 1.25, 0.65, 0.9], font_size=8.2)
para('有效清单共 13 项，其中 11 项 public、2 项 internal。完整 16 条记录及排除原因另存于 04_数据与清单/文档版本与有效清单.csv。')
image_with_caption('02-version-selection.png', '图 2  版本选择与有效文档清单（raw=16、active=13）', width=5.55)

heading('四、切分、来源与索引血缘', 1)
para('切分窗口 size=160，重叠 overlap=32，因此步长为 128。每次取左闭右开区间 [start,end)，chunk_id 由 doc_id、版本和起止偏移组成。由于本课正文短于窗口，片段均从 0 开始；例如 access@v1:0-84、budget@v1:0-78、cache@v1:0-69、citation@v1:0-72。看到 chunk_id 就能回到具体文档版本和原文位置。')
para('索引把源文档哈希与实验四统计快照哈希一起纳入身份。本次源文档 SHA-256 为 386bb12f...b47b，统计快照 SHA-256 为 d9d4eb24...5466c；索引版本为 e6a6b9a7...c5eb，索引文件 SHA-256 为 965538cd...c8858。只要任一输入变化，旧索引就不应继续回答。')
image_with_caption('03-index-summary.png', '图 3  词法索引摘要、血缘哈希与三种排序 Top-3（同屏显示 run_id）', width=5.55)
image_with_caption('04-chunk-offsets.png', '图 4  片段数量与前四个 chunk_id 的原文偏移', width=5.15)

heading('五、TF-IDF、BM25 与 RRF 的实际结果', 1)
para('中文连续文本被拆成相邻二元组，例如“算力配额”变成“算力、力配、配额”；CPU、event_id 等英文数字串保持完整词项并统一为小写。TF-IDF 的平滑 IDF 为 log((1+N)/(1+df))+1，矩阵按行归一化后与归一化查询向量点积，所得分数是余弦相似度，不是概率。')
add_table(['方法', 'Top-1', 'Top-2', 'Top-3', '解释'], [
    ['TF-IDF', 'cache 0.332905', 'upload 0.151696', 'access 0.000000', '问题与缓存规则共享多个二元组，upload 只部分相关。'],
    ['BM25', 'cache 7.075022', 'upload 4.387245', 'access 0.000000', '带词频饱和和长度归一化，分数量纲与余弦不同。'],
    ['RRF', 'cache 0.032787', 'upload 0.032258', 'access 0.031746', '只融合名次；三者都有正 RRF，但 access 原始分为 0。'],
], widths=[0.75, 1.35, 1.35, 1.35, 1.5], font_size=7.8)
para('RRF 示例可直接核算：cache 在两种排序中均为第 1，得 1/(60+1)+1/(60+1)=0.0327869；upload 两次均为第 2，得 1/62+1/62=0.0322581；access 两次均为第 3，得 1/63+1/63=0.0317460。RRF 大于 0 只表示该片段参与了排序，不能证明它支持回答。access 的 TF-IDF 与 BM25 原始分均为 0，却因“有名次”得到正融合分，这就是必须结合原始相关性和证据门控的原因。')

heading('六、权限先于排序与未知标签失效关闭', 1)
para('基线查询“内部维护窗口”以 public 角色执行时，结果中只有 11 个 public 片段，不包含 maintenance 或 incident；以 internal 角色执行时，Top-3 为 maintenance、incident、access。这个结果说明过滤发生在排序之前：内部片段不会先占据公开候选集，再被事后删除。')
image_with_caption('05-permission-baseline.png', '图 5  public/internal 权限过滤基线结果', width=5.85)
para('原实现只保证“internal 可看全部”，因此当片段被误写成 partner 或 visibility 缺失时，internal 角色仍可能看到未知标签。本人在 search() 构造 allowed 的局部逻辑中增加可见性白名单：只有显式 public 或 internal 才进入候选，再应用角色条件。未修改规则正文、doc_id 或评价标签。')
code_block('allowed = [\n    i for i, c in enumerate(index[chunks])\n    if c.get(visibility) in {public, internal}\n    and (role == internal or c[visibility] == public)\n]')
para('改动后的 probe-block-01-recovered 运行显示：正常 public 查询包含 cache；正常 internal 查询包含 maintenance；把内存副本中的 maintenance 改为 partner 后，internal 与 public 结果都不再包含 maintenance，其他正常 public/internal 片段仍可检索。该负例证明未知标签采用 fail-closed，而不是把未知值当成 internal。')
image_with_caption('06-fail-closed.png', '图 6  正常正例与未知 visibility 负例的失效关闭验证', width=5.9)

heading('七、两条自拟查询与来源核对', 1)
para('基础路径要求用所选关键词方法改写两条查询，保留一条成功和一条失败。两次运行均为 public、k=3、TF-IDF。')
add_table(['类型', '自拟问题', 'Top-1 与分数', '判断'], [
    ['成功', '每周算力配额是多少分钟？', 'quota@v2:0-54，0.442979', '原文词项重合，正确命中最新版本。'],
    ['失败', '每星期计算额度多少？', 'access@v1:0-84，0.000000', '同义表达没有足够相同二元组，Top-3 均为 0 分。'],
], widths=[0.75, 2.2, 1.65, 1.65], font_size=8.1)
para('成功查询的首条命中为 quota@v2:0-54，说明版本选择、切分和来源定位能够连通；v2 正文说明每个用户每周有 120 分钟 CPU 推理时间，配额在周一零点重置。失败查询返回 access、budget、cache 三条 0 分结果，没有把 quota 放入 Top-3。原因不是权限过滤，而是“每星期、计算额度”与正文“每周、CPU 推理时间、配额”缺少相同字符二元组。词法检索不理解近义关系，因此真实系统应在下一阶段增加证据阈值与拒答策略，不能把“返回了三条”误当成“找到了证据”。')
image_with_caption('07-query-success.png', '图 7  自拟查询成功：quota@v2 首位命中', width=5.65)
image_with_caption('08-query-synonym-failure.png', '图 8  自拟同义查询失败：Top-3 均为 0 分', width=5.65)

heading('八、故障注入与索引恢复', 1)
para('故障实验在 TemporaryDirectory 创建的临时目录中进行，不覆盖课程正文。先复制 documents.jsonl 并构建索引；随后只向源文件追加一个换行，再调用 validate_index。虽然规则语义没有变化，文件字节和 SHA-256 已经变化，因此旧索引抛出 StaleIndexError 并拒绝服务。')
add_table(['阶段', '结果'], [
    ['旧索引版本', 'e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb'],
    ['预期失败', '源文档已变化，旧索引拒绝服务；重新运行 lab05'],
    ['重建后版本', '0cd03d8368f404ccb7fb9cce0282f2a7f7b19e081c69f4fe42d8c54f91aa25e3'],
    ['校验结果', 'version_changed=True；source_sha256_changed=True'],
], widths=[1.35, 4.95], font_size=8.2)
para('恢复方式是使用同一源文件重新 build_index，而不是手改 knowledge.manifest.json。当前以字节级哈希识别变化，策略保守但可审计；缺点是无意义的空行也会触发重建。该故障与恢复记录保存在 failure_recovery.txt，运行 run_id 为 21640778c27f485cb61311936e3c957b。')
image_with_caption('09-stale-index-recovery.png', '图 9  源文件变化导致旧索引拒绝服务，重建后版本改变', width=5.9)

heading('九、结果分析与概念说明', 1)
para('1. 为什么先过滤撤回状态，再选择最大版本？因为撤回的是最新修订本身。若先排除 withdrawn 再找最大值，旧版本会被重新提升为现行规则，形成“复活旧规则”的错误。正确顺序是先按 doc_id 选最大 version，再检查该版本的审核状态。', first_line=False)
para('2. 词法分数能否当概率？不能。TF-IDF 余弦是归一化向量点积，BM25 是带饱和与长度归一化的词频打分，二者都可能落在不同范围，且没有经过概率校准。RRF 只使用名次，也不是概率或证据置信度。', first_line=False)
para('3. 为什么在检索前过滤权限？检索前过滤能阻止无权片段进入候选集，也不会占用 Top-K 名额或进入生成上下文。生成后删敏感词只是输出清洗，无法弥补模型已经看到内部资料的问题。', first_line=False)
para('4. 未知 visibility 为什么应关闭而不是放行？未知值无法证明调用者有权读取。若默认放行，错误标签或攻击者构造字段可能泄露内部资料；fail-closed 只允许显式 public/internal，安全边界更清楚。', first_line=False)
para('5. 为什么文档与统计快照都要进入索引血缘？规则文本决定“制度上允许什么”，实验四统计决定“实际处理了多少请求”，两类事实必须对应同一时点。只记录“最新版”字符串或只记录统计数字，无法证明答案来自同一批输入。', first_line=False)
para('6. 本实验与语义检索的边界是什么？字符二元组能稳定处理原词和部分词形，但不能自动识别“每星期”与“每周”、“计算额度”与“算力配额”的语义等价。BGE 路径可用于对照，但本实验按同分基础路径完成，未启用本地模型。', first_line=False)

heading('十、结论', 1)
para('本实验完成了 16 条规则记录到 13 份有效文档、13 个可追溯片段的转换，建立了含源文档哈希与实验四统计哈希的 lexical 索引。TF-IDF 对“缓存键应包含哪些信息？”的首条命中为 cache@v1:0-69，分数 0.332905；BM25 与 RRF 的排序结果也已实测。')
para('个人改动把未知 visibility 从 internal 可见改为两种角色都不可见，正常 public/internal 正例保留，partner 负例被排除。两条自拟查询分别展示了原文词项命中和同义改写失败，说明词法检索的分数不是概率，返回候选也不等于拥有足够证据。')
para('故障实验证明：源文件只增加一个换行也会改变字节级身份，旧索引会拒绝服务；重新构建后 index_version 发生变化。最终材料包括代码差异、索引清单、检索结果、正负例、失败恢复、运行 JSON/HTML 和截图，能够按 run_id 与学号逐项复核。')
para('本实验的局限是仅使用中文二元组词法检索，没有神经语义表示、重排器或向量数据库；对同义改写、跨段语义和复杂问句的召回有限。实验四统计只作为血缘输入，不把统计数字塞进规则文本让检索器猜测。')

heading('十一、运行证据索引', 1)
add_table(['用途', 'run_id', '截图'], [
    ['开始身份', '2525af9e595043d58d19ad2de9997843', '证据目录 JSON/HTML'],
    ['环境与解释器', '2655e5023cf94779b1801c857e60218d', '01-environment.png'],
    ['版本选择', 'fb67ae828717478aa36695f9b3d8e4db', '02-version-selection.png'],
    ['索引摘要', 'de8f19532f4d4f11a57e7cadec1908bf', '03-index-summary.png'],
    ['片段偏移', '078c99ca1cac41daaaec7f47072a458c', '04-chunk-offsets.png'],
    ['权限基线', 'b178e32fa7214e26bda24707ad4af6dd', '05-permission-baseline.png'],
    ['失效关闭', '8d1b6c5325a64073847b3a3938dc64d8', '06-fail-closed.png'],
    ['查询成功', 'f503457c493e4ae99ddcee0f7afb1333', '07-query-success.png'],
    ['查询失败', 'b4ed1326e6c843028a7a17a11e84f617', '08-query-synonym-failure.png'],
    ['故障恢复', '21640778c27f485cb61311936e3c957b', '09-stale-index-recovery.png'],
    ['最终身份', 'f3dae33580a34426b44a24b4e4493cb5', '10-final-identity.png'],
], widths=[1.35, 2.7, 2.15], font_size=7.7)
para('主检索运行 ca24f9acf82f49e5b1c9d5a749f3684e 的检索 JSON 为 03_业务结果/retrieval.json；改动前基线为 evidence/原始结果/baseline_lexical.json，并附原生身份旁证。代码改动见 02_代码与改动/changes.diff。所有评分截图均在 Chrome 中打开原生证据 HTML 后取得，保留学号 2410311411、实验/项目号 05、run_id 和真实结果。', first_line=False)
para('本报告已内嵌全部有效评分截图、关键代码差异、查询结果和故障恢复输出，提交时仅需这一份报告，无需另附提交文件夹或压缩包。', first_line=False)
image_with_caption('10-final-identity.png', '图 10  实验五最终身份（学号、实验号 05 与 run_id 同屏）', width=3.85)

heading('十二、代码仓库', 1)
para('实验一至实验五的报告、代码、业务结果、运行 JSON/HTML 与截图已汇总到以下仓库：', first_line=False)
para('https://github.com/wxzn222/cloud_computing_and_bigdata_processing', bold=True, first_line=False)
para('报告正文学号：2410311411　　实验/项目号：05', bold=True, first_line=False)

section = doc.sections[0]
footer_paragraph = section.footer.paragraphs[0]
footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer_paragraph.add_run('学号 2410311411　|　实验五　规则文档整理与可解释检索')
set_run_font(run, '宋体', 8.5)

force_black(doc.paragraphs)
for table_obj in doc.tables:
    for row_obj in table_obj.rows:
        for cell_obj in row_obj.cells:
            force_black(cell_obj.paragraphs)
for section_obj in doc.sections:
    for story in (
        section_obj.header, section_obj.footer, section_obj.first_page_header,
        section_obj.first_page_footer, section_obj.even_page_header, section_obj.even_page_footer,
    ):
        force_black(story.paragraphs)
        for table_obj in story.tables:
            for row_obj in table_obj.rows:
                for cell_obj in row_obj.cells:
                    force_black(cell_obj.paragraphs)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUTPUT))
print(OUTPUT.resolve())
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables))
