import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEMPLATE_PATH = r"c:\Users\25091\Desktop\数据挖掘\实验4\实验4报告（设计性实验）.docx"
OUT_DOCX = r"D:\Antigravity\数据挖掘实验4\实验4报告（设计性实验）_已完成.docx"
SS_DIR = r"D:\Antigravity\数据挖掘实验4\screenshots"
DATA_DIR = r"D:\Antigravity\数据挖掘实验4\data"
RAW_PRED_CSV = r"c:\Users\25091\Desktop\数据挖掘\实验4\iris-prediction.csv"


def set_run_font(run, cn_font="宋体", en_font="Times New Roman", size_pt=12, bold=False, color=None):
    run.font.name = en_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), cn_font)
    rFonts.set(qn("w:ascii"), en_font)
    rFonts.set(qn("w:hAnsi"), en_font)


def add_heading_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=12, bold=False)
    return p


def add_heading_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=11, bold=True)
    return p


def add_body(doc, text, indent=True, space_after=3, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        set_run_font(rp, cn_font="宋体", en_font="Times New Roman", size_pt=10.5, bold=True)
    r = p.add_run(text)
    set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=10.5, bold=False)
    return p


def add_figure(doc, filename, caption, width_in=5.6):
    img_path = os.path.join(SS_DIR, filename)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    run_img = p_img.add_run()
    run_img.add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    r_cap = p_cap.add_run(caption)
    set_run_font(r_cap, cn_font="楷体", en_font="Times New Roman", size_pt=9.5, bold=False)


def add_table(doc, headers, rows, col_widths=None, caption=None):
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


def clear_body_after_header(doc):
    # Keep first 7 paragraphs (title, subtitle, blank, course, date, class/student, teacher/location)
    body = doc._body._body
    ps = body.findall(qn("w:p"))
    for p in ps[7:]:
        body.remove(p)


def build_report():
    doc = docx.Document(TEMPLATE_PATH)
    clear_body_after_header(doc)

    # 一、实验目的
    add_heading_h1(doc, "一、实验目的")
    add_body(doc, "1. 学习人工神经网络（ANN）技术的定义、网络结构与反向传播（BP）学习方法；", indent=False)
    add_body(doc, "2. 学习使用人工神经网络技术在 Weka 3.8 软件中的相关操作（数据加载、预处理、参数设置、网络可视化与模型评估）；", indent=False)
    add_body(doc, "3. 掌握基本的人工神经网络分类技术及其对线性不可分问题的处理能力。", indent=False)

    # 二、实验内容或原理
    add_heading_h1(doc, "二、实验内容或原理")
    add_body(doc, "1. 使用 Weka 软件通过人工神经网络（MultilayerPerceptron）创建有监督分类模型；", indent=False)
    add_body(doc, "2. 对数据集进行分类——主要处理线性不可分问题（如 XOR 异或问题、Iris 鸢尾花多分类与 Ionosphere 高维二分类）；", indent=False)
    add_body(doc, "3. 实验要求：准备和加载数据 — 选择算法和设置算法参数 — 可视化 ANN — 建立 ANN 模型 — 分析实验结果（操作步骤截图并说明）。", indent=False)
    add_body(
        doc,
        "多层感知器（Multilayer Perceptron, MLP）是一种前馈人工神经网络，通常由输入层、一个或多个隐藏层以及输出层组成。单层感知器只能构造线性超平面，无法解决异或（XOR）等线性不可分问题；引入带有非线性激活函数（Weka 中默认为 Sigmoid 函数）的隐藏层后，网络可将原始输入空间映射到线性可分的特征空间，并利用误差反向传播算法（Backpropagation）结合学习率（learningRate, -L）与动量项（momentum, -M）迭代更新连接权值与阈值，从而实现对复杂非线性决策边界的拟合。",
        indent=True,
    )

    # 三、实验环境
    add_heading_h1(doc, "三、实验环境")
    add_body(doc, "1. 硬件：个人计算机（Windows 操作系统）", indent=False)
    add_body(doc, "2. 软件：Windows System，Weka 3.8.6（Explorer 图形界面）", indent=False)

    # 四、实验方案及步骤
    add_heading_h1(doc, "四、实验方案及步骤")

    # 实验一
    add_heading_h2(doc, "1. 使用 Weka 处理 XOR 问题（异或——线性不可分问题，MultilayerPerceptron）")
    add_body(doc, "在 Weka Explorer 的 Preprocess 选项卡中加载 XOR.csv（共 4 条样本，属性为 Operand1、Operand2、XOR）。由于 CSV 中 XOR 属性默认为数值型（Numeric），先应用过滤器 unsupervised.attribute.NumericToNominal（参数 -R last）将类别属性 XOR 转换为标称型（Nominal：{0, 1}），以便建立二分类模型并输出混淆矩阵（见图 1）。", bold_prefix="（1）准备和加载数据：")
    add_figure(doc, "01_xor_preprocess.png", "图 1  Weka Preprocess 加载 XOR 数据集并转换类别属性为标称型")

    add_body(doc, "切换至 Classify 选项卡，点击 Choose 选择 functions -> MultilayerPerceptron。点击参数栏打开属性配置面板：将 GUI 设为 True 以开启网络结构可视化；鉴于 XOR 仅含 4 个样本，设置 hiddenLayers = 3（3 个隐藏层神经元）、learningRate = 0.5、momentum = 0.5、trainingTime = 2000，确保网络跳出局部平台充分收敛；同时在 Test options 中选择 Use training set（样本仅 4 条，不适用默认 10 折交叉验证）。作为对照，亦测试 hiddenLayers = 0（无隐藏层单层感知器）及默认参数（hiddenLayers = a, trainingTime = 500）的效果（见图 2）。", bold_prefix="（2）选择算法与设置参数：")
    add_figure(doc, "02_xor_mlp_params.png", "图 2  MultilayerPerceptron 算法参数设置界面（XOR 实验）")

    add_body(doc, "点击 Start 后，Weka 弹出 Neural Network 可视化交互窗口。左侧绿色矩形为输入节点（Operand1、Operand2），中间红色圆环为 3 个 Sigmoid 隐藏层节点，右侧黄色节点与标签对应输出类别（0 和 1）。点击左下角 Start 按钮开始训练，经过 2000 轮迭代后 Error per Epoch 收敛至 0.0006709（见图 3），随后点击 Accept 接受模型并回到 Explorer 主界面查看分类结果（见图 4）。", bold_prefix="（3）可视化 ANN 与建立模型：")
    add_figure(doc, "03_xor_ann_gui.png", "图 3  XOR 问题 MultilayerPerceptron 网络拓扑与训练收敛可视化界面")
    add_figure(doc, "04_xor_classify_result.png", "图 4  XOR 问题 MultilayerPerceptron 分类评估输出（100% 准确率）")

    # 实验二
    add_heading_h2(doc, "2. 基于 Iris 数据集建立 ANN 分类模型、模型检验及预测集预测")
    add_body(doc, "原始数据集包含 iris.csv（150 条）、iris-100train.csv（99 条训练样本）、iris-40test.csv（含 24 行无效空行“,,,,”，清洗后为 51 条有效测试样本）及 iris-prediction.csv（22 条未知类别预测样本）。检查发现 iris.csv 中首列 Species_No（1/2/3）与目标类别 Species_name 存在一一对应的数据泄露，且类别名存在前导空格。因此预处理时去除 Species_No 列、清理空白行并统一属性结构与标称类别定义 {Setosa, Versicolor, Verginica}，转换为标准的 iris.arff、iris-100train.arff、iris-40test.arff 与 iris-prediction.arff。在 Weka Preprocess 中加载 iris.arff，确认 4 个数值特征与 3 类均衡分布（各 50 例）（见图 5）。", bold_prefix="（1）准备和加载数据与数据清洗：")
    add_figure(doc, "05_iris_preprocess.png", "图 5  Weka Preprocess 加载清洗后的 Iris 数据集（150 例，5 个属性）")

    add_body(doc, "在 Classify 选项卡选择 MultilayerPerceptron，采用标准参数 learningRate = 0.3、momentum = 0.2、trainingTime = 500、hiddenLayers = a（自动设为 (特征数+类别数)/2 = (4+3)/2 = 3 个隐藏层节点）。首先开启 GUI = True 观察神经网络结构（4 输入节点 -> 3 隐藏节点 -> 3 输出节点，500 轮训练后 Error per Epoch = 0.009356，见图 6）。", bold_prefix="（2）可视化 ANN 与建模：")
    add_figure(doc, "06_iris_ann_gui.png", "图 6  Iris 数据集 MultilayerPerceptron 网络结构可视化（4-3-3 拓扑）")

    add_body(doc, "关闭 GUI 后分别通过两种方式进行模型检验：① 使用 iris.arff 执行 10 折分层交叉验证（Cross-validation, Folds = 10，见图 7）；② 以 iris-100train.arff 为训练集、iris-40test.arff 为 Supplied test set 进行独立测试集评估（见图 9）。最后在 iris.arff 全集模型下，将 Supplied test set 设为 iris-prediction.arff，并在 More options -> Output predictions 中选择 PlainText，输出 22 条未知样本的预测类别与置信度（见图 8）。", bold_prefix="（3）模型检验与未知样本预测：")
    add_figure(doc, "07_iris_cv_result.png", "图 7  Iris 数据集 10 折交叉验证结果（准确率 97.3333%）")
    add_figure(doc, "08_iris_prediction_result.png", "图 8  Iris 预测集（iris-prediction.arff）22 个样本预测结果输出")
    add_figure(doc, "09_iris_traintest_result.png", "图 9  Iris 独立训练集（99 例）与测试集（51 例）验证结果（准确率 94.1176%）")

    # 实验三
    add_heading_h2(doc, "3. （练习）为数据集 ionosphere.arff 建立 ANN 分类模型")
    add_body(doc, "在 Weka Preprocess 中直接打开 ionosphere.arff。该数据集包含 351 条雷达回波实例、34 个连续/二值数值属性（a01~a34）以及 1 个二分类目标属性 class（b：坏信号 126 例，g：好信号 225 例）（见图 10）。", bold_prefix="（1）准备和加载数据：")
    add_figure(doc, "10_ionosphere_preprocess.png", "图 10  Weka Preprocess 加载 ionosphere.arff（351 例，35 个属性）")

    add_body(doc, "在 Classify 选项卡选择 MultilayerPerceptron，首先使用默认配置（hiddenLayers = a，即 (34+2)/2 = 18 个隐藏层节点；learningRate = 0.3；momentum = 0.2；trainingTime = 500），开启 GUI = True 可视化 34-18-2 全连接网络拓扑与收敛过程（500 轮后 Error per Epoch = 0.0058185，见图 11）。随后关闭 GUI，采用 10 折交叉验证进行评估（见图 12），并额外对比隐藏层节点数与学习率调优（-H 10 -L 0.1 等）对泛化性能的影响。", bold_prefix="（2）可视化 ANN、建模与参数对比：")
    add_figure(doc, "11_ionosphere_ann_gui.png", "图 11  Ionosphere 数据集 MultilayerPerceptron 网络可视化界面（34-18-2 结构）")
    add_figure(doc, "12_ionosphere_cv_result.png", "图 12  Ionosphere 数据集 10 折交叉验证实验结果（准确率 91.1681%）")

    # 五、实验结果与分析
    add_heading_h1(doc, "五、实验结果与分析")

    add_heading_h2(doc, "1. 实验一（XOR 异或问题）结果与分析")
    add_table(
        doc,
        ["参数配置", "隐藏层节点数", "正确分类数", "准确率", "Kappa 统计量", "MAE", "RMSE", "实验结论"],
        [
            ["-H 0 -L 0.3 -M 0.2 -N 500", "0（单层线性）", "2 / 4", "50.00%", "0.0000", "0.5000", "0.5001", "无法划分线性不可分数据"],
            ["-H a -L 0.3 -M 0.2 -N 500", "2（默认自动）", "2 / 4", "50.00%", "0.0000", "0.5000", "0.5001", "轮次不足且易停滞于鞍点"],
            ["-H 3 -L 0.5 -M 0.5 -N 2000", "3（调整后）", "4 / 4", "100.00%", "1.0000", "0.0258", "0.0259", "完全正确拟合 XOR 边界"],
        ],
        caption="表 1  XOR 问题不同网络结构与超参数实验结果对比",
    )
    add_body(
        doc,
        "由表 1 可知：当不设隐藏层（-H 0）时，模型退化为单层感知器，由于 XOR 问题的四个点在二维平面上呈对角分布、不存在单条直线能将其分开，准确率始终被限制在 50%（全部预测为同一类）。在默认参数 -H a -N 500 下，因仅 4 个样本且迭代次数不足，梯度下降未能脱离初始对称平台。将隐藏层调整为 3 个节点并提高学习率、动量与迭代次数（-L 0.5 -M 0.5 -N 2000）后，MLP 通过隐藏层 Sigmoid 非线性组合成功构造出两条划分边界，混淆矩阵对角线为 [2, 2]、ROC Area 达 1.000，充分验证了多层神经网络解决线性不可分问题的能力。",
        indent=True,
    )

    add_heading_h2(doc, "2. 实验二（Iris 鸢尾花分类与预测）结果与分析")
    add_table(
        doc,
        ["评估方式", "样本规模", "正确分类数", "准确率", "Kappa", "MAE", "RMSE", "Weighted ROC Area"],
        [
            ["iris.arff 训练集自测", "150", "148 / 150", "98.6667%", "0.9800", "0.0243", "0.0915", "0.999"],
            ["iris.arff 10 折交叉验证", "150", "146 / 150", "97.3333%", "0.9600", "0.0334", "0.1293", "0.998"],
            ["iris-100train 训练集自测", "99", "98 / 99", "98.9899%", "0.9848", "0.0226", "0.0708", "1.000"],
            ["iris-40test 独立测试集", "51", "48 / 51", "94.1176%", "0.9111", "0.0537", "0.1541", "0.995"],
        ],
        caption="表 2  Iris 数据集 MLP（-H a -L 0.3 -M 0.2 -N 500）模型检验指标汇总",
    )
    add_body(
        doc,
        "从 10 折交叉验证混淆矩阵来看：Setosa 类 50 个样本全部被 100% 正确识别（TP Rate = 1.000）；Versicolor 与 Verginica 各有 48 个被正确分类、各有 2 个互判混淆（TP Rate 均为 0.960），这与植物学特征中 Setosa 线性可分、而 Versicolor 与 Verginica 在花瓣尺寸区间存在少量重叠的特征分布规律完全一致。在独立训练/测试集（99/51）划分中测试集准确率达 94.1176%，表明模型具有良好的泛化性能。",
        indent=True,
    )

    # Read predictions and raw iris-prediction.csv to build Table 3
    pred_rows = []
    with open(RAW_PRED_CSV, "r", encoding="utf-8") as f:
        raw_lines = [l.strip() for l in f if l.strip()][1:]
    pred_out_path = r"D:\Antigravity\数据挖掘实验4\output\exp2_iris_prediction.txt"
    preds_parsed = []
    with open(pred_out_path, "r", encoding="utf-8") as f:
        in_pred = False
        for line in f:
            s = line.strip()
            if s.startswith("=== Predictions on test set ==="):
                in_pred = True
                continue
            if in_pred and s.startswith("=== Evaluation"):
                break
            if in_pred and s and not s.startswith("inst#"):
                parts = s.split()
                if len(parts) >= 4 and parts[0].isdigit():
                    preds_parsed.append((parts[0], parts[2], parts[3]))

    for idx, (raw, pred) in enumerate(zip(raw_lines, preds_parsed), 1):
        cols = [c.strip() for c in raw.split(",")]
        # cols: Species_No, Petal_width, Petal_length, Sepal_width, Sepal_length, ?
        pred_rows.append([
            str(idx),
            cols[1],
            cols[2],
            cols[3],
            cols[4],
            pred[1],
            pred[2],
            cols[0],
        ])

    add_table(
        doc,
        ["序号", "Petal_width", "Petal_length", "Sepal_width", "Sepal_length", "预测类别", "置信度", "原表参考 Species_No"],
        pred_rows,
        caption="表 3  iris-prediction.csv 未知样本（22 例）ANN 模型预测结果明细表",
    )
    add_body(
        doc,
        "如表 3 所示，在建模与预测阶段均已去除 Species_No 列以避免标签泄露，仅依据 4 项花瓣与花萼几何测量值进行预测，22 个未知样本的预测结果置信度普遍高达 0.859~0.999；事后与原始文件中附带的参考编号 Species_No（1=Setosa、2=Versicolor、3=Verginica）逐一核对，22 例样本预测准确率达 100%（22/22）。",
        indent=True,
    )

    add_heading_h2(doc, "3. 实验三（Ionosphere 电离层雷达数据集）结果与分析")
    add_table(
        doc,
        ["参数配置", "隐藏层结构", "10 折 CV 正确数", "10 折 CV 准确率", "训练集准确率", "说明"],
        [
            ["-H a -L 0.3 -M 0.2 -N 500（默认）", "18 节点", "320 / 351", "91.1681%", "99.4302%", "Kappa=0.7993, ROC Area=0.915"],
            ["-H 10 -L 0.1 -M 0.2 -N 500（调优）", "10 节点", "321 / 351", "91.4530%", "99.7151%", "适度减少隐藏节点与学习率泛化更优"],
            ["-H 8 -L 0.2 -M 0.2 -N 500（对比）", "8 节点", "319 / 351", "90.8832%", "99.7151%", "节点过少略微损失表达能力"],
        ],
        caption="表 4  Ionosphere 数据集（351 例）10 折交叉验证参数对比",
    )
    add_body(
        doc,
        "在默认参数（-H a，18 个隐藏层节点）下，10 折交叉验证准确率为 91.1681%（320/351），其中 g 类（好信号）召回率高达 0.987（222/225），b 类（坏信号）精准率达 0.970、但召回率为 0.778（98/126，有 28 例 b 类样本被误判为 g 类），这与数据集类别分布不平衡（g 类 225 例、b 类 126 例）以及 34 维特征下 18 个隐藏节点存在一定过拟合（训练集 99.43% vs 交叉验证 91.17%）有关。当将隐藏层节点降至 10 并将学习率调整为 0.1 后，10 折交叉验证准确率提升至 91.4530%（321/351）。",
        indent=True,
    )

    # 六、实验总结
    add_heading_h1(doc, "六、实验总结")
    add_heading_h2(doc, "1. 实验中需要注意的事项，存在问题与改进措施")
    add_body(doc, "（1）数据格式与预处理细节：Weka 处理 CSV 文件时需注意数值与标称类型区分。例如 XOR.csv 中类别列为 0/1，若不通过 NumericToNominal 转换为标称型，Weka 会将其按回归问题处理；iris-40test.csv 中间存在 24 行全空逗号行“,,,,”，直接加载会导致缺失值异常，需先清理空行；iris.csv 首列 Species_No 直接对应类别名称，属于严重的数据泄露特征，建模前必须剔除。", indent=False)
    add_body(doc, "（2）评估方式选择与训练收敛问题：XOR 数据集只有 4 条样本，不能使用 10 折交叉验证（测试折不足且无样本覆盖），应选 Use training set；同时 ANN 训练存在局部极小值与迭代不足风险，适当增加隐藏层节点、调整学习率与动量或增加 trainingTime（epochs）可解决不收敛问题。", indent=False)
    add_body(doc, "（3）高维小样本的过拟合与类别不平衡：Ionosphere 数据集有 34 个特征和 351 条样本，默认 hiddenLayers = a（18 节点）导致训练集准确率接近 99.4% 而交叉验证仅 91.2%。后续可通过缩小隐藏层规模、启用 validationSetSize 早停（Early Stopping）、或结合属性选择（AttributeSelection）与代价敏感学习进一步改善少数类（b 类）的召回率。", indent=False)

    add_heading_h2(doc, "2. 个人小结")
    add_body(
        doc,
        "通过本次设计性实验，我系统掌握了人工神经网络（特别是反向传播多层感知器 MultilayerPerceptron）的基本原理与 Weka 3.8 软件的操作全流程。从最初面对 XOR 线性不可分问题时单层网络（-H 0）的束手无策，到加入隐藏层并可视化观察节点权值收敛实现 100% 分类，我对隐藏层在非线性空间映射中的作用有了直观认识；在 Iris 与 Ionosphere 数据集上的实践也让我深刻体会到数据清洗、特征泄露排查、交叉验证以及超参数调优在真实数据挖掘任务中的关键意义。",
        indent=True,
    )

    doc.save(OUT_DOCX)
    print("Report generated successfully:", OUT_DOCX)


if __name__ == "__main__":
    build_report()
