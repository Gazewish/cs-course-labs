import weka.classifiers.functions.MultilayerPerceptron;
import weka.classifiers.evaluation.output.prediction.PlainText;
import weka.core.Instances;
import weka.core.converters.ArffLoader;
import weka.gui.GenericObjectEditor;
import weka.gui.PropertySheetPanel;
import weka.gui.explorer.ClassifierPanel;
import weka.gui.explorer.Explorer;
import weka.gui.explorer.PreprocessPanel;

import javax.imageio.ImageIO;
import javax.swing.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.FileWriter;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Set;

public class WekaGuiRunner {

    private static final String DATA_DIR = "D:\\Antigravity\\数据挖掘实验4\\data";
    private static final String SS_DIR = "D:\\Antigravity\\数据挖掘实验4\\screenshots";
    private static final String OUT_DIR = "D:\\Antigravity\\数据挖掘实验4\\output";

    private static Object getField(Object obj, String name) throws Exception {
        Class<?> cls = obj.getClass();
        while (cls != null) {
            try {
                Field f = cls.getDeclaredField(name);
                f.setAccessible(true);
                return f.get(obj);
            } catch (NoSuchFieldException e) {
                cls = cls.getSuperclass();
            }
        }
        throw new NoSuchFieldException(name + " on " + obj.getClass().getName());
    }

    private static void setField(Object obj, String name, Object val) throws Exception {
        Class<?> cls = obj.getClass();
        while (cls != null) {
            try {
                Field f = cls.getDeclaredField(name);
                f.setAccessible(true);
                f.set(obj, val);
                return;
            } catch (NoSuchFieldException e) {
                cls = cls.getSuperclass();
            }
        }
        throw new NoSuchFieldException(name + " on " + obj.getClass().getName());
    }

    private static void saveWindowScreenshot(Window win, String filename) throws Exception {
        final File out = new File(SS_DIR, filename);
        SwingUtilities.invokeAndWait(() -> {
            win.validate();
            win.repaint();
        });
        Thread.sleep(400);
        SwingUtilities.invokeAndWait(() -> {
            try {
                int w = Math.max(win.getWidth(), 400);
                int h = Math.max(win.getHeight(), 300);
                BufferedImage img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
                Graphics2D g2 = img.createGraphics();
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
                win.paintAll(g2);
                g2.dispose();
                ImageIO.write(img, "png", out);
                System.out.println("Saved screenshot: " + out.getAbsolutePath() + " (" + w + "x" + h + ")");
            } catch (Exception ex) {
                ex.printStackTrace();
            }
        });
    }

    private static void saveText(String filename, String content) throws Exception {
        File f = new File(OUT_DIR, filename);
        try (FileWriter fw = new FileWriter(f, StandardCharsets.UTF_8)) {
            fw.write(content);
        }
    }

    private static void loadArffIntoExplorer(Explorer explorer, String arffName) throws Exception {
        ArffLoader loader = new ArffLoader();
        loader.setFile(new File(DATA_DIR, arffName));
        Instances data = loader.getDataSet();
        if (data.classIndex() == -1) {
            data.setClassIndex(data.numAttributes() - 1);
        }
        PreprocessPanel pp = explorer.getPreprocessPanel();
        SwingUtilities.invokeAndWait(() -> pp.setInstances(data));
        Thread.sleep(400);
    }

    private static ClassifierPanel getClassifierPanel(Explorer explorer) throws Exception {
        @SuppressWarnings("unchecked")
        java.util.Vector<Explorer.ExplorerPanel> panels =
                (java.util.Vector<Explorer.ExplorerPanel>) getField(explorer, "m_Panels");
        for (Explorer.ExplorerPanel p : panels) {
            if (p instanceof ClassifierPanel) {
                return (ClassifierPanel) p;
            }
        }
        throw new IllegalStateException("ClassifierPanel not found");
    }

    private static void selectTab(Explorer explorer, int index) throws Exception {
        JTabbedPane tabs = explorer.getTabbedPane();
        SwingUtilities.invokeAndWait(() -> tabs.setSelectedIndex(index));
        Thread.sleep(300);
    }

    private static void waitForClassifierDone(ClassifierPanel cp) throws Exception {
        JButton startBtn = (JButton) getField(cp, "m_StartBut");
        for (int i = 0; i < 600; i++) {
            final boolean[] enabled = new boolean[1];
            SwingUtilities.invokeAndWait(() -> enabled[0] = startBtn.isEnabled());
            if (enabled[0]) {
                Thread.sleep(300);
                return;
            }
            Thread.sleep(200);
        }
        throw new RuntimeException("Timed out waiting for classifier to finish");
    }

    private static JButton findButtonByText(Container root, String text) {
        for (Component c : root.getComponents()) {
            if (c instanceof JButton && text.equals(((JButton) c).getText())) {
                return (JButton) c;
            }
            if (c instanceof Container) {
                JButton b = findButtonByText((Container) c, text);
                if (b != null) return b;
            }
        }
        return null;
    }

    private static void runAndCaptureAnnGui(
            Explorer explorer,
            ClassifierPanel cp,
            MultilayerPerceptron mlpWithGui,
            String guiScreenshotName
    ) throws Exception {
        Set<Window> before = new HashSet<>();
        for (Window w : Window.getWindows()) {
            if (w.isVisible()) before.add(w);
        }

        GenericObjectEditor ce = (GenericObjectEditor) getField(cp, "m_ClassifierEditor");
        JRadioButton trainBut = (JRadioButton) getField(cp, "m_TrainBut");
        JButton startBtn = (JButton) getField(cp, "m_StartBut");

        SwingUtilities.invokeAndWait(() -> {
            ce.setValue(mlpWithGui);
            trainBut.doClick();
            startBtn.doClick();
        });

        // Wait for MultilayerPerceptron GUI JFrame ("Neural Network")
        JFrame nnFrame = null;
        for (int i = 0; i < 100; i++) {
            for (Window w : Window.getWindows()) {
                if (w instanceof JFrame && w.isVisible() && !before.contains(w)) {
                    nnFrame = (JFrame) w;
                    break;
                }
            }
            if (nnFrame != null) break;
            Thread.sleep(150);
        }
        if (nnFrame == null) {
            throw new RuntimeException("MLP GUI JFrame did not appear");
        }

        final JFrame frameRef = nnFrame;
        SwingUtilities.invokeAndWait(() -> {
            frameRef.setSize(900, 650);
            frameRef.setLocation(120, 80);
            frameRef.validate();
        });
        Thread.sleep(400);

        JButton nnStart = findButtonByText(frameRef, "Start");
        JButton nnAccept = findButtonByText(frameRef, "Accept");
        if (nnStart == null || nnAccept == null) {
            throw new RuntimeException("Could not find Start/Accept buttons in Neural Network GUI");
        }

        SwingUtilities.invokeAndWait(nnStart::doClick);

        // Wait until training stops (button label reverts from "Stop" to "Start")
        for (int i = 0; i < 600; i++) {
            final String[] txt = new String[1];
            SwingUtilities.invokeAndWait(() -> txt[0] = nnStart.getText());
            if ("Start".equals(txt[0]) && i > 2) {
                break;
            }
            Thread.sleep(150);
        }
        Thread.sleep(400);
        saveWindowScreenshot(frameRef, guiScreenshotName);

        SwingUtilities.invokeAndWait(nnAccept::doClick);
        waitForClassifierDone(cp);
    }

    private static void scrollOutputToBottom(ClassifierPanel cp) throws Exception {
        JTextArea outText = (JTextArea) getField(cp, "m_OutText");
        SwingUtilities.invokeAndWait(() -> {
            int len = outText.getDocument().getLength();
            outText.setCaretPosition(len);
        });
        Thread.sleep(200);
    }

    private static void captureClassifierOutputTopAndBottom(
            JFrame explorerFrame,
            ClassifierPanel cp,
            String topName,
            String bottomName,
            String textOutName
    ) throws Exception {
        JTextArea outText = (JTextArea) getField(cp, "m_OutText");
        final String[] fullText = new String[1];
        SwingUtilities.invokeAndWait(() -> {
            fullText[0] = outText.getText();
            outText.setCaretPosition(0);
        });
        saveText(textOutName, fullText[0]);
        Thread.sleep(200);
        if (topName != null) {
            saveWindowScreenshot(explorerFrame, topName);
        }
        if (bottomName != null) {
            scrollOutputToBottom(cp);
            saveWindowScreenshot(explorerFrame, bottomName);
        }
    }

    private static void captureMlpParameterDialog(MultilayerPerceptron mlp, String filename) throws Exception {
        JDialog dlg = new JDialog((Frame) null, "weka.gui.GenericObjectEditor", false);
        PropertySheetPanel psp = new PropertySheetPanel();
        psp.setTarget(mlp);
        dlg.getContentPane().setLayout(new BorderLayout());
        dlg.getContentPane().add(psp, BorderLayout.CENTER);
        JPanel btns = new JPanel(new FlowLayout(FlowLayout.RIGHT));
        btns.add(new JButton("OK"));
        btns.add(new JButton("Cancel"));
        dlg.getContentPane().add(btns, BorderLayout.SOUTH);
        SwingUtilities.invokeAndWait(() -> {
            dlg.pack();
            dlg.setSize(Math.max(dlg.getWidth(), 440), Math.max(dlg.getHeight(), 520));
            dlg.setLocation(200, 120);
            dlg.setVisible(true);
        });
        Thread.sleep(400);
        saveWindowScreenshot(dlg, filename);
        SwingUtilities.invokeAndWait(dlg::dispose);
    }

    public static void main(String[] args) throws Exception {
        new File(SS_DIR).mkdirs();
        new File(OUT_DIR).mkdirs();

        UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());

        Explorer explorer = new Explorer();
        JFrame frame = new JFrame("Weka Explorer");
        frame.getContentPane().setLayout(new BorderLayout());
        frame.getContentPane().add(explorer, BorderLayout.CENTER);
        SwingUtilities.invokeAndWait(() -> {
            frame.setSize(1120, 760);
            frame.setLocation(40, 20);
            frame.setVisible(true);
        });
        Thread.sleep(500);

        ClassifierPanel cp = getClassifierPanel(explorer);
        GenericObjectEditor ce = (GenericObjectEditor) getField(cp, "m_ClassifierEditor");
        JRadioButton trainBut = (JRadioButton) getField(cp, "m_TrainBut");
        JRadioButton cvBut = (JRadioButton) getField(cp, "m_CVBut");
        JRadioButton testSplitBut = (JRadioButton) getField(cp, "m_TestSplitBut");
        JButton startBtn = (JButton) getField(cp, "m_StartBut");
        GenericObjectEditor predEditor = (GenericObjectEditor) getField(cp, "m_ClassificationOutputEditor");

        // ==================== EXPERIMENT 1: XOR ====================
        loadArffIntoExplorer(explorer, "XOR.arff");
        selectTab(explorer, 0);
        saveWindowScreenshot(frame, "01_xor_preprocess.png");

        MultilayerPerceptron xorMlp = new MultilayerPerceptron();
        xorMlp.setHiddenLayers("3");
        xorMlp.setLearningRate(0.5);
        xorMlp.setMomentum(0.5);
        xorMlp.setTrainingTime(2000);
        xorMlp.setGUI(true);
        captureMlpParameterDialog(xorMlp, "02_xor_mlp_params.png");

        selectTab(explorer, 1);
        runAndCaptureAnnGui(explorer, cp, xorMlp, "03_xor_ann_gui.png");
        captureClassifierOutputTopAndBottom(frame, cp, null, "04_xor_classify_result.png", "exp1_xor_result.txt");

        // Also run XOR with -H 0 (linear baseline) and save text
        MultilayerPerceptron xorLinear = new MultilayerPerceptron();
        xorLinear.setHiddenLayers("0");
        xorLinear.setLearningRate(0.3);
        xorLinear.setMomentum(0.2);
        xorLinear.setTrainingTime(500);
        xorLinear.setGUI(false);
        SwingUtilities.invokeAndWait(() -> {
            ce.setValue(xorLinear);
            trainBut.doClick();
            startBtn.doClick();
        });
        waitForClassifierDone(cp);
        captureClassifierOutputTopAndBottom(frame, cp, null, null, "exp1_xor_linear_h0.txt");

        // ==================== EXPERIMENT 2: IRIS ====================
        loadArffIntoExplorer(explorer, "iris.arff");
        selectTab(explorer, 0);
        saveWindowScreenshot(frame, "05_iris_preprocess.png");

        MultilayerPerceptron irisMlpGui = new MultilayerPerceptron();
        irisMlpGui.setHiddenLayers("a");
        irisMlpGui.setLearningRate(0.3);
        irisMlpGui.setMomentum(0.2);
        irisMlpGui.setTrainingTime(500);
        irisMlpGui.setGUI(true);

        selectTab(explorer, 1);
        runAndCaptureAnnGui(explorer, cp, irisMlpGui, "06_iris_ann_gui.png");

        // Iris 10-fold CV
        MultilayerPerceptron irisMlp = new MultilayerPerceptron();
        irisMlp.setHiddenLayers("a");
        irisMlp.setLearningRate(0.3);
        irisMlp.setMomentum(0.2);
        irisMlp.setTrainingTime(500);
        irisMlp.setGUI(false);
        SwingUtilities.invokeAndWait(() -> {
            ce.setValue(irisMlp);
            cvBut.doClick();
            startBtn.doClick();
        });
        waitForClassifierDone(cp);
        captureClassifierOutputTopAndBottom(frame, cp, null, "07_iris_cv_result.png", "exp2_iris_cv_result.txt");

        // Iris Supplied test set -> iris-prediction.arff with PlainText output
        ArffLoader predLoader = new ArffLoader();
        predLoader.setFile(new File(DATA_DIR, "iris-prediction.arff"));
        predLoader.getStructure();
        setField(cp, "m_TestLoader", predLoader);
        setField(cp, "m_TestClassIndex", 4);
        PlainText pt = new PlainText();
        SwingUtilities.invokeAndWait(() -> {
            predEditor.setValue(pt);
            testSplitBut.doClick();
            startBtn.doClick();
        });
        waitForClassifierDone(cp);
        captureClassifierOutputTopAndBottom(frame, cp, null, "08_iris_prediction_result.png", "exp2_iris_prediction.txt");

        // Iris 100train -> 40test
        loadArffIntoExplorer(explorer, "iris-100train.arff");
        selectTab(explorer, 1);
        ArffLoader test40Loader = new ArffLoader();
        test40Loader.setFile(new File(DATA_DIR, "iris-40test.arff"));
        test40Loader.getStructure();
        setField(cp, "m_TestLoader", test40Loader);
        setField(cp, "m_TestClassIndex", 4);
        SwingUtilities.invokeAndWait(() -> {
            predEditor.setValue(new weka.classifiers.evaluation.output.prediction.Null());
            ce.setValue(irisMlp);
            testSplitBut.doClick();
            startBtn.doClick();
        });
        waitForClassifierDone(cp);
        captureClassifierOutputTopAndBottom(frame, cp, null, "09_iris_traintest_result.png", "exp2_iris_traintest.txt");

        // ==================== EXPERIMENT 3: IONOSPHERE ====================
        loadArffIntoExplorer(explorer, "ionosphere.arff");
        selectTab(explorer, 0);
        saveWindowScreenshot(frame, "10_ionosphere_preprocess.png");

        MultilayerPerceptron ionoMlpGui = new MultilayerPerceptron();
        ionoMlpGui.setHiddenLayers("a");
        ionoMlpGui.setLearningRate(0.3);
        ionoMlpGui.setMomentum(0.2);
        ionoMlpGui.setTrainingTime(500);
        ionoMlpGui.setGUI(true);

        selectTab(explorer, 1);
        runAndCaptureAnnGui(explorer, cp, ionoMlpGui, "11_ionosphere_ann_gui.png");

        MultilayerPerceptron ionoMlp = new MultilayerPerceptron();
        ionoMlp.setHiddenLayers("a");
        ionoMlp.setLearningRate(0.3);
        ionoMlp.setMomentum(0.2);
        ionoMlp.setTrainingTime(500);
        ionoMlp.setGUI(false);
        SwingUtilities.invokeAndWait(() -> {
            ce.setValue(ionoMlp);
            cvBut.doClick();
            startBtn.doClick();
        });
        waitForClassifierDone(cp);
        captureClassifierOutputTopAndBottom(frame, cp, null, "12_ionosphere_cv_result.png", "exp3_ionosphere_cv_result.txt");

        SwingUtilities.invokeAndWait(frame::dispose);
        System.out.println("ALL DONE SUCCESSFULLY");
        System.exit(0);
    }
}
