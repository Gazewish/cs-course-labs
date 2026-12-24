import os
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEMPLATE_PATH = r"c:\Users\25091\Desktop\数据挖掘\实验3\实验3报告（设计性实验）.docx"
OUT_DOCX = r"D:\Antigravity\数据挖掘实验3\实验3报告（设计性实验）_重做完成.docx"
SS_DIR = r"D:\Antigravity\数据挖掘实验3\screenshots"
CLUSTERED_ARFF = r"D:\Antigravity\数据挖掘实验3\data\bank-data-clustered.arff"
VOTE_ARFF = r"c:\Users\25091\Desktop\数据挖掘\实验3\vote.arff"


def set_run_font(run, cn_font="宋体", en_font="Times New Roman", size_pt=10.5, bold=False):
    run.font.name = en_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), cn_font)
    rFonts.set(qn("w:ascii"), en_font)
    rFonts.set(qn("w:hAnsi"), en_font)


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=12, bold=False)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=11, bold=True)
    return p


def add_body(doc, text, indent=True, space_after=3, bold_prefix=None, size_pt=10.5):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        set_run_font(rp, cn_font="宋体", en_font="Times New Roman", size_pt=size_pt, bold=True)
    r = p.add_run(text)
    set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=size_pt, bold=False)
    return p


def add_figure(doc, filename, caption, width_in=5.5):
    img_path = os.path.join(SS_DIR, filename)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    r_cap = p_cap.add_run(caption)
    set_run_font(r_cap, cn_font="楷体", en_font="Times New Roman", size_pt=9.5, bold=False)


def add_table(doc, headers, rows, caption=None, col_widths=None):
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(4)
        p_cap.paragraph_format.space_after = Pt(2)
        rc = p_cap.add_run(caption)
        set_run_font(rc, cn_font="黑体", en_font="Times New Roman", size_pt=10, bold=False)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=9.5, bold=True)
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "E8EEF5")
        cell._tc.get_or_add_tcPr().append(shading)

    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=9, bold=False)

    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Inches(w)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(3)


def clear_template_body(doc):
    # Remove all tables and all paragraphs after P06 (teacher/location)
    body = doc._body._body
    for tbl in list(body.findall(qn("w:tbl"))):
        body.remove(tbl)
    ps = list(body.findall(qn("w:p")))
    for p in ps[7:]:
        body.remove(p)


def get_cluster0_ids():
    with open(CLUSTERED_ARFF, "r", encoding="utf-8") as f:
        lines = f.readlines()
    idx = next(i for i, l in enumerate(lines) if l.lower().startswith("@data"))
    ids = []
    for l in lines[idx + 1:]:
        s = l.strip()
        if not s:
            continue
        parts = s.split(",")
        if parts[-1] == "cluster1":
            ids.append(parts[0])
    return ids


def get_vote_missing_stats():
    with open(VOTE_ARFF, "r", encoding="utf-8") as f:
        lines = f.readlines()
    attrs = [l.split()[1].strip("'") for l in lines if l.lower().startswith("@attribute")]
    idx = next(i for i, l in enumerate(lines) if l.lower().startswith("@data"))
    rows = [l.strip().split(",") for l in lines[idx + 1:] if l.strip() and not l.strip().startswith("%")]
    stats = []
    for i, a in enumerate(attrs):
        cnt = sum(1 for r in rows if r[i] == "?")
        stats.append([str(i + 1), a, str(cnt), f"{cnt / len(rows) * 100:.2f}%"])
    return stats


def build_report():
    doc = docx.Document(TEMPLATE_PATH)
    clear_template_body(doc)

    # 一、实验目的
    add_h1(doc, "一、实验目的")
    add_body(doc, "1. 学习数据关联规则分析（Apriori）和聚类分析（K-Means）的基本定义、核心度量与算法原理；", indent=False)
    add_body(doc, "2. 掌握使用 Weka 3.8 软件中 Preprocess、Associate 及 Cluster 选项卡的规范操作流程；", indent=False)
    add_body(doc, "3. 掌握关联规则挖掘与无监督聚类模型的参数调优、结果解读及可视化分析技术。", indent=False)

    # 二、实验内容或原理
    add_h1(doc, "二、实验内容或原理")
    add_body(doc, "1. 使用 Weka 软件中 Apriori 算法为购物篮数据集与美国国会投票数据集生成频繁项集与关联规则；", indent=False)
    add_body(doc, "2. 使用 Weka 软件中 SimpleKMeans 算法对银行客户数据进行聚类分析，优化聚类数并可视化聚类结果；", indent=False)
    add_body(doc, "3. 实验要求：准备数据 — 预处理数据 — 选择算法和设置参数 — 生成规则/聚类与可视化 — 分析实验结果（操作步骤截图并说明）。", indent=False)
    add_body(
        doc,
        "Apriori 算法基于“频繁项集的所有非空子集也必为频繁项集”的先验性质，通过逐层连接与剪枝搜索满足最小支持度（Support）的频繁项集，并依据置信度（Confidence）、提升度（Lift）、杠杆率（Leverage）与确信度（Conviction）筛选强关联规则。SimpleKMeans 算法则通过迭代计算样本到各簇质心的欧氏距离（名义属性采用 0/1 匹配距离，数值属性经标准化后计算平方差）最小化簇内误差平方和（SSE），将无标签数据划分为结构清晰的若干客户群。",
        indent=True,
    )

    # 三、实验环境
    add_h1(doc, "三、实验环境")
    add_body(doc, "1. 硬件：个人计算机（Windows 操作系统）", indent=False)
    add_body(doc, "2. 软件：Windows System，Weka 3.8.6（Explorer 图形界面）", indent=False)

    # 四、实验方案及步骤
    add_h1(doc, "四、实验方案及步骤")

    # 任务 1
    add_h2(doc, "1. MarketBasket 数据集 Apriori 频繁项集与关联规则挖掘")
    add_body(
        doc,
        "（1）文件格式转换：在 Weka Explorer 的 Preprocess 选项卡点击 Open file... 加载原始 MarketBasket.csv（10 条交易记录，5 个商品属性：Book、Sneaker、Earphone、DVD、Juice），此时属性取值为 {Yes, No}（见图 1）；点击 Save... 可直接将其保存为 Weka 标准 ARFF 格式（MarketBasket.arff）。",
        indent=False,
    )
    add_figure(doc, "01_marketbasket_csv_preprocess.png", "图 1  Preprocess 加载 MarketBasket.csv 并查看初始属性分布")
    add_body(
        doc,
        "（2）将 Yes 替换为 1、No 替换为 0 的方法：在 Preprocess 的 Filter 栏点击 Choose，选择 filters -> unsupervised -> attribute -> RenameNominalValues，设置 attributeIndices = first-last、valueReplacements = Yes:1,No:0，点击 Apply 执行后，所有 5 个属性的标称取值全部由 {Yes, No} 转换为 {1, 0}（见图 2）。（注：亦可采用 Edit... 面板修改或在转换 ARFF 前批量替换文本实现相同效果。）",
        indent=False,
    )
    add_figure(doc, "02_marketbasket_rename_01.png", "图 2  使用 RenameNominalValues 过滤器将 Yes 替换为 1、No 替换为 0")
    add_body(
        doc,
        "（3）算法参数设置与规则生成：切换至 Associate 选项卡，选择 Apriori，打开参数配置面板将 outputItemSets 设为 True 以输出全部频繁项集，设置 numRules = 100、lowerBoundMinSupport = 0.2、minMetric = 0.8（见图 3），点击 Start 运行后，在右侧 Associator output 窗口依次查看生成的全部频繁项集 L(1)~L(5)（见图 4）与前 100 条高置信度关联规则（见图 5）。",
        indent=False,
    )
    add_figure(doc, "03_marketbasket_apriori_params.png", "图 3  MarketBasket 实验 Apriori 参数配置界面（outputItemSets=True）", width_in=4.2)
    add_figure(doc, "04_marketbasket_apriori_itemsets.png", "图 4  MarketBasket 生成的频繁项集列表 L(1)~L(5)")
    add_figure(doc, "05_marketbasket_apriori_rules.png", "图 5  MarketBasket 生成的关联规则输出界面")

    # 任务 2
    add_h2(doc, "2. 美国国会议员投票数据集（vote.arff）Apriori 关联规则挖掘与缺失值分析")
    add_body(
        doc,
        "在 Preprocess 选项卡打开 vote.arff（共 435 名议员实例，包含 16 项法案投票属性与 1 项党派类别 Class {democrat, republican}，见图 6）。切换至 Associate 选项卡选择 Apriori（默认参数 lowerBoundMinSupport = 0.1、minMetric = 0.9、numRules = 10），点击 Start 生成频繁项集与最优 10 条关联规则（见图 7）。",
        indent=False,
    )
    add_figure(doc, "06_vote_preprocess.png", "图 6  Weka Preprocess 加载 vote.arff 及缺失值统计")
    add_figure(doc, "07_vote_apriori_result.png", "图 7  vote.arff 数据集 Apriori 算法关联规则输出")
    add_body(
        doc,
        "该二元标称型数据中存在大量缺失值“?”：经统计，435 条记录中共有 203 条记录含有缺失值，累计 392 个缺失单元格（其中第 16 项法案 export-administration-act-south-africa 缺失高达 104 例，占比 23.91%，Class 无缺失）。根据数据集注释文档，这里的“?”并非录入错误，而是代表议员在实际表决中的“弃权（voted present）”、“为避免利益冲突而回避投票（voted present to avoid conflict of interest）”或“未投票/未表态（did not vote）”。Weka 的 Apriori 在计算项集支持度时不会把“?”视作 y 或 n，因此高缺失率法案的支持度相对偏低。",
        bold_prefix="缺失值思考回答：",
        indent=True,
    )

    # 任务 3
    add_h2(doc, "3. bank-data.arff K-Means 聚类分析、最优 K 选择与可视化")
    add_body(
        doc,
        "（1）数据预处理：在 Preprocess 选项卡加载 bank-data.arff（600 条客户记录、12 个属性）。由于首列 id（ID12101~ID12700）为唯一标识编号，不具备聚类度量意义且会干扰欧氏距离计算，使用 Remove 过滤器（-R 1）移除 id 列，保留 11 个有效客户特征（见图 8）。",
        indent=False,
    )
    add_figure(doc, "08_bank_preprocess_noid.png", "图 8  bank-data.arff 预处理移除 id 属性后的 11 个特征")
    add_body(
        doc,
        "（2）寻找最佳聚类数与建模：切换至 Cluster 选项卡选择 SimpleKMeans，保持默认随机种子 seed = 10、maxIterations = 500，依次测试 numClusters = 2, 3, 4, 5, 6, 7, 8 时的簇内误差平方和（SSE），绘制肘部法则曲线（见图 11）。可见 K 从 2 增至 4 时 SSE 由 1737.279 快速降至 1451.727，而 K=5 时反而小幅反弹至 1452.392，拐点特征清晰，因此确定最佳聚类数 K = 4（参数界面见图 9，聚类质心与簇分布见图 10）。",
        indent=False,
    )
    add_figure(doc, "09_bank_kmeans_params.png", "图 9  SimpleKMeans 最优参数配置界面（numClusters=4, seed=10）", width_in=4.2)
    add_figure(doc, "10_bank_kmeans_result.png", "图 10  bank-data.arff（K=4）K-Means 聚类质心与统计结果")
    add_figure(doc, "13_bank_sse_elbow.png", "图 11  K=2~8 簇内误差平方和（SSE）肘部法则对比曲线")
    add_body(
        doc,
        "（3）聚类可视化与提取第一个簇样本编号：在 Result list 右键选择 Visualize cluster assignments，将 X 轴设为 income、Y 轴设为 age、Colour 设为 Cluster，观察不同年龄与收入区间下 4 个客户簇的空间分布（见图 12）。为在保留样本 id 的前提下精确提取第一个簇（Cluster 0）的所有样本编号，在 Preprocess 对原始 bank-data.arff 应用 AddCluster 过滤器（指定 SimpleKMeans -N 4 -S 10 且设置 ignoredAttributeIndices = 1），即可生成带 cluster 属性的标注数据（见图 13），从中筛选 cluster = cluster1（对应 Cluster 0）即可得到全部 114 个样本编号。",
        indent=False,
    )
    add_figure(doc, "11_bank_cluster_visualize.png", "图 12  Weka 聚类结果散点可视化（X=income, Y=age, Colour=Cluster）")
    add_figure(doc, "12_bank_addcluster_preprocess.png", "图 13  使用 AddCluster 过滤器（忽略 id）为样本追加 cluster 标签")

    # 任务 4：思考问题
    add_h2(doc, "4. 思考问题解答")
    add_body(
        doc,
        "聚类虽属于无监督学习，但在实际应用中同样存在“模型拟合（确定质心）”与“样本划分（分配簇标签）”两个阶段。选择 Use training set（训练集）时，Weka 利用当前数据计算各簇质心并对训练集本身进行划分和统计，适用于探索性分析；选择 Supplied test set（测试集）或 Percentage split 时，Weka 先在训练集上训练聚类模型并固定质心，再将新样本按最近质心规则分配到已有簇中，用于验证聚类结构稳定性或为新客户群体归类。因此，根据任务目的（仅探索划分、复用模型评估泛化，还是结合已有类别标签进行 Classes to clusters evaluation 外部评估），需要灵活调整 Cluster mode。",
        bold_prefix="a) 为什么 Weka 做聚类时会出现训练集/测试集选项按钮及需要调整 Cluster mode：",
        indent=True,
    )
    add_body(
        doc,
        "在 Weka 聚类结果可视化窗口（Visualize cluster assignments）中，窗口顶部直接提供 X、Y 与 Colour 下拉框，可根据业务分析重点自主选取关键连续变量作为纵横坐标（如本实验选择 X = income、Y = age 观察客户收入与年龄分布），并将 Colour 设为 Cluster 以颜色区分不同簇；若使用 Weka 主界面 Visualize 选项卡的散点矩阵，则需要先通过 AddCluster 过滤器把簇编号写入数据集属性列，再在矩阵中按“列属性 = 横坐标 X、行属性 = 纵坐标 Y”点击交叉散点格，并将底部 Colour 下拉框设为新增的 cluster 属性。",
        bold_prefix="b) 在做可视化的时候如何确定纵横坐标的显示内容：",
        indent=True,
    )

    # 五、实验结果与分析
    add_h1(doc, "五、实验结果与分析")

    # 5.1 MarketBasket
    add_h2(doc, "1. MarketBasket 频繁项集与关联规则分析")
    add_body(
        doc,
        "在最小支持度 0.25（对应 ≥ 2~3 条记录，下限设为 0.2）、最小置信度 0.80 下，Apriori 共迭代 15 个周期，生成了全部 85 个频繁项集，其中 1-项集 L(1)=10 个、2-项集 L(2)=29 个、3-项集 L(3)=33 个、4-项集 L(4)=12 个、5-项集 L(5)=1 个，并生成 100 条满足阈值的关联规则。表 1 摘录了正购买方向（=1）的代表性高价值频繁项集与前 10 条最强规则。",
        indent=True,
    )
    add_table(
        doc,
        ["规则序号", "前件（Antecedent）", "后件（Consequent）", "支持记录数", "置信度 (Conf)", "提升度 (Lift)", "业务解读"],
        [
            ["1", "Juice=0", "Earphone=1", "4 -> 4", "1.00", "1.43", "未买果汁的顾客 100% 购买了耳机"],
            ["2", "Book=1, DVD=1", "Earphone=1", "4 -> 4", "1.00", "1.43", "购买图书与 DVD 者常连带购买耳机"],
            ["3", "Book=1, Earphone=1", "DVD=1", "4 -> 4", "1.00", "1.25", "图书与耳机组合强关联购买 DVD"],
            ["6", "Earphone=0", "Juice=1", "3 -> 3", "1.00", "1.67", "未买耳机的顾客均购买了果汁"],
            ["7", "Book=0, Juice=1", "DVD=1", "3 -> 3", "1.00", "1.25", "买果汁未买书的顾客偏向购买 DVD"],
            ["11", "Earphone=1", "DVD=1", "7 -> 6", "0.86", "1.07", "7 位买耳机的顾客中有 6 位同时买了 DVD"],
            ["12", "Juice=1", "DVD=1", "6 -> 5", "0.83", "1.04", "6 位买果汁的顾客中有 5 位同时买了 DVD"],
        ],
        caption="表 1  MarketBasket 数据集代表性关联规则汇总（Yes=1, No=0）",
    )
    add_body(
        doc,
        "分析可知：DVD（8/10）、Earphone（7/10）与 Juice（6/10）是热销核心商品；在正购买组合中，Book=1 ∧ DVD=1 ⇒ Earphone=1 与 Book=1 ∧ Earphone=1 ⇒ DVD=1 的置信度均达 1.00（4/4），提升度分别为 1.43 和 1.25，表明“图书 + 音像（DVD）+ 耳机”具有极强的捆绑消费特征，适合做联合促销推荐。同时可以看到，当把 No 替换为 0 后作为常规标称值参与挖掘时，Apriori 会同时生成包含“=0（未购买）”的负相关规则（如规则 1、6），若仅关心商品共现推荐，可在预处理阶段用 NominalToBinary 或将 0 设为缺失值以过滤否定项。",
        indent=True,
    )

    # 5.2 Vote
    add_h2(doc, "2. Vote 数据集关联规则与缺失值分析")
    add_table(
        doc,
        ["规则序号", "前件条件", "后件结论", "支持数", "置信度", "提升度 (Lift)"],
        [
            ["1", "budget-resolution=y, physician-fee-freeze=n", "Class=democrat", "219 -> 219", "1.00", "1.63"],
            ["2", "budget-resolution=y, physician-fee-freeze=n, contras=y", "Class=democrat", "198 -> 198", "1.00", "1.63"],
            ["3", "physician-fee-freeze=n, aid-to-nicaraguan-contras=y", "Class=democrat", "211 -> 210", "1.00", "1.62"],
            ["4", "physician-fee-freeze=n, education-spending=n", "Class=democrat", "202 -> 201", "1.00", "1.62"],
            ["5", "physician-fee-freeze=n", "Class=democrat", "247 -> 245", "0.99", "1.62"],
            ["6", "el-salvador-aid=n, Class=democrat", "aid-to-nicaraguan-contras=y", "200 -> 197", "0.98", "1.77"],
            ["7", "el-salvador-aid=n", "aid-to-nicaraguan-contras=y", "208 -> 204", "0.98", "1.76"],
            ["8", "budget-resolution=y, contras=y, Class=democrat", "physician-fee-freeze=n", "203 -> 198", "0.98", "1.72"],
            ["9", "el-salvador-aid=n, aid-to-nicaraguan-contras=y", "Class=democrat", "204 -> 197", "0.97", "1.57"],
            ["10", "aid-to-nicaraguan-contras=y, Class=democrat", "physician-fee-freeze=n", "218 -> 210", "0.96", "1.70"],
        ],
        caption="表 2  vote.arff 最优 10 条关联规则汇总（最小支持度 0.45，196 例）",
    )
    add_body(
        doc,
        "由表 2 可见，在最低支持度 0.45（196 例）与置信度 0.90 条件下共生成 L(1)=20、L(2)=17、L(3)=6、L(4)=1 个频繁项集。议员投票倾向与所属党派（Class）高度绑定：例如反对医师费用冻结（physician-fee-freeze=n）同时支持预算决议或中美洲援助法案的议员，几乎 100% 属于民主党（democrat），提升度普遍在 1.57~1.77 之间，且“反对萨尔瓦多援助（el-salvador-aid=n）”与“支持尼加拉瓜反政府武装援助（aid-to-nicaraguan-contras=y）”存在高达 0.98 的正向强联动（Lift=1.76）。各属性缺失值分布见表 3。",
        indent=True,
    )
    add_table(
        doc,
        ["序号", "法案属性名称", "缺失值 (?) 数量", "缺失比例"],
        get_vote_missing_stats(),
        caption="表 3  vote.arff 各属性缺失值（弃权/未表态）统计表",
    )

    # 5.3 Bank-data
    add_h2(doc, "3. Bank-data K-Means 聚类结果、客户画像与 Cluster 0 样本编号")
    add_table(
        doc,
        ["聚类数 K", "簇内误差平方和 (SSE)", "各簇样本规模分布", "趋势评价"],
        [
            ["2", "1737.279", "247 / 353", "划分过粗，误差大"],
            ["3", "1568.473", "154 / 251 / 195", "SSE 显著下降"],
            ["4", "1451.727", "114 / 206 / 180 / 100", "肘部拐点，客户群体语义最清晰（最佳）"],
            ["5", "1452.392", "89 / 108 / 117 / 110 / 176", "SSE 出现小幅反弹，进入平缓段"],
            ["6", "1360.872", "72 / 166 / 71 / 58 / 99 / 134", "簇数增多导致群组过细"],
            ["7", "1327.282", "55 / 53 / 69 / 53 / 99 / 128 / 143", "边际收益递减"],
            ["8", "1248.050", "50 / 82 / 55 / 55 / 77 / 85 / 115 / 81", "过度拆分"],
        ],
        caption="表 4  Bank-data 不同 K 值（seed=10）K-Means 聚类 SSE 对比",
    )
    add_table(
        doc,
        ["簇编号", "样本数（占比）", "age 均值", "sex", "region", "income 均值", "married", "car", "save_act", "pep", "客户群体画像"],
        [
            ["Cluster 0", "114 (19%)", "37.19", "MALE", "TOWN", "23301.15", "NO", "NO", "YES", "NO", "年轻未婚储蓄型人群"],
            ["Cluster 1", "206 (34%)", "45.03", "FEMALE", "INNER_CITY", "29692.77", "YES", "YES", "YES", "NO", "中年已婚有车女性主群"],
            ["Cluster 2", "180 (30%)", "45.66", "MALE", "INNER_CITY", "31257.46", "YES", "NO", "YES", "YES", "高收入购买 PEP 核心人群"],
            ["Cluster 3", "100 (17%)", "37.01", "FEMALE", "TOWN", "21150.34", "YES", "NO", "NO", "NO", "小镇低收入无储蓄账户人群"],
        ],
        caption="表 5  K=4 时各簇质心特征与银行客户群体业务分析",
    )
    add_body(
        doc,
        "由表 5 与图 12 散点分布可见，K=4 时 4 个簇在业务上具有高度可区分性：其中 Cluster 2（180 人，占比 30%）拥有最高的平均年龄（45.66 岁）与最高平均收入（31,257.46），且集中于城区（INNER_CITY）与已婚有储蓄账户群体，是唯一质心属性 pep = YES（购买个人股权计划）的簇，可作为银行重点精准营销对象；而 Cluster 3（100 人，占比 17%）平均收入最低（21,150.34）且无储蓄账户（save_act=NO），购买股权意愿低。",
        indent=True,
    )

    c0_ids = get_cluster0_ids()
    add_body(
        doc,
        f"第一个簇（Cluster 0，对应 AddCluster 输出的 cluster1）共包含 {len(c0_ids)} 个样本，全部样本编号如下：\n"
        + "、".join(c0_ids) + "。",
        bold_prefix="第一个簇（Cluster 0）全部样本编号：",
        indent=True,
        size_pt=9.5,
    )

    # 六、实验总结
    add_h1(doc, "六、实验总结")
    add_h2(doc, "1. 实验中需要注意的事项，存在问题与改进措施")
    add_body(doc, "（1）ID 类属性必须排除：在对 bank-data.arff 进行聚类前，必须通过 Remove 移除 id 属性或在 Cluster 面板中使用 Ignore attributes 忽略 id，否则高基数唯一编号将扭曲距离计算；若需回溯各簇样本编号，可结合 AddCluster 过滤器实现“忽略 id 聚类 + 保留 id 输出”。", indent=False)
    add_body(doc, "（2）名义替换与项集完整性：MarketBasket 数据中将 Yes/No 替换为 1/0 时，若直接采用离散二值编码（{1,0}），0 也会参与频繁项集组合，产生否定型规则；若仅需正向购物推荐，可将 0 替换为缺失值“?”或使用 NominalToBinary 并配合 treatZeroAsMissing 参数。同时需开启 outputItemSets=True 并调大 numRules，才能输出“所有”频繁项集与规则。", indent=False)
    add_body(doc, "（3）K-Means 初始化敏感性与改进：实验中 K=5 时 SSE 出现略微反弹（1452.392 > 1451.727），说明传统随机初始化易受初始质心影响。实践中可多次更换随机种子或将 initializationMethod 调整为 k-means++，并结合肘部法则与轮廓系数综合评估最佳 K 值。", indent=False)

    add_h2(doc, "2. 个人小结")
    add_body(
        doc,
        "通过本次综合性实验的完整重做与系统梳理，我深入掌握了 Weka 3.8 软件进行关联规则挖掘（Apriori）与聚类分析（SimpleKMeans）的标准工作流：不仅学会了运用 RenameNominalValues 完成数据编码转换、正确理解选举数据中缺失值“?”的业务语义及对支持度的影响，还熟练运用肘部法则优选最佳聚类数 K=4、利用散点可视化剖析高收入 PEP 客户群特征，并通过 AddCluster 精准提取出目标簇的全部样本编号，显著提升了对无监督数据挖掘工程细节的把控能力。",
        indent=True,
    )

    doc.save(OUT_DOCX)
    print("Lab 3 report saved to:", OUT_DOCX)


if __name__ == "__main__":
    build_report()
