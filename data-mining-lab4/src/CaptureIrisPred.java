import weka.classifiers.functions.MultilayerPerceptron;
import weka.classifiers.evaluation.output.prediction.PlainText;
import weka.core.Instances;
import weka.core.converters.ArffLoader;
import weka.gui.GenericObjectEditor;
import weka.gui.explorer.ClassifierPanel;
import weka.gui.explorer.Explorer;

import javax.imageio.ImageIO;
import javax.swing.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.lang.reflect.Field;

public class CaptureIrisPred {
    private static Object getField(Object obj, String name) throws Exception {
        Class<?> cls = obj.getClass();
        while (cls != null) {
            try { Field f = cls.getDeclaredField(name); f.setAccessible(true); return f.get(obj); }
            catch (NoSuchFieldException e) { cls = cls.getSuperclass(); }
        }
        throw new NoSuchFieldException(name);
    }
    private static void setField(Object obj, String name, Object val) throws Exception {
        Class<?> cls = obj.getClass();
        while (cls != null) {
            try { Field f = cls.getDeclaredField(name); f.setAccessible(true); f.set(obj, val); return; }
            catch (NoSuchFieldException e) { cls = cls.getSuperclass(); }
        }
        throw new NoSuchFieldException(name);
    }
    public static void main(String[] args) throws Exception {
        UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        Explorer explorer = new Explorer();
        JFrame frame = new JFrame("Weka Explorer");
        frame.getContentPane().add(explorer, BorderLayout.CENTER);
        SwingUtilities.invokeAndWait(() -> { frame.setSize(1120, 760); frame.setVisible(true); });

        ArffLoader trainLoader = new ArffLoader();
        trainLoader.setFile(new File("D:\\Antigravity\\数据挖掘实验4\\data\\iris.arff"));
        Instances data = trainLoader.getDataSet();
        data.setClassIndex(data.numAttributes() - 1);
        SwingUtilities.invokeAndWait(() -> {
            explorer.getPreprocessPanel().setInstances(data);
            explorer.getTabbedPane().setSelectedIndex(1);
        });
        Thread.sleep(300);

        @SuppressWarnings("unchecked")
        java.util.Vector<Explorer.ExplorerPanel> panels = (java.util.Vector<Explorer.ExplorerPanel>) getField(explorer, "m_Panels");
        ClassifierPanel cp = (ClassifierPanel) panels.stream().filter(p -> p instanceof ClassifierPanel).findFirst().get();
        GenericObjectEditor ce = (GenericObjectEditor) getField(cp, "m_ClassifierEditor");
        GenericObjectEditor predEditor = (GenericObjectEditor) getField(cp, "m_ClassificationOutputEditor");
        JRadioButton testSplitBut = (JRadioButton) getField(cp, "m_TestSplitBut");
        JButton startBtn = (JButton) getField(cp, "m_StartBut");
        JTextArea outText = (JTextArea) getField(cp, "m_OutText");

        ArffLoader predLoader = new ArffLoader();
        predLoader.setFile(new File("D:\\Antigravity\\数据挖掘实验4\\data\\iris-prediction.arff"));
        predLoader.getStructure();
        setField(cp, "m_TestLoader", predLoader);
        setField(cp, "m_TestClassIndex", 4);

        MultilayerPerceptron mlp = new MultilayerPerceptron();
        mlp.setHiddenLayers("a"); mlp.setLearningRate(0.3); mlp.setMomentum(0.2); mlp.setTrainingTime(500);
        SwingUtilities.invokeAndWait(() -> {
            ce.setValue(mlp);
            predEditor.setValue(new PlainText());
            testSplitBut.doClick();
            startBtn.doClick();
        });
        for (int i = 0; i < 200; i++) {
            final boolean[] ok = new boolean[1];
            SwingUtilities.invokeAndWait(() -> ok[0] = startBtn.isEnabled());
            if (ok[0]) break;
            Thread.sleep(150);
        }
        Thread.sleep(300);
        SwingUtilities.invokeAndWait(() -> {
            String txt = outText.getText();
            int idx = txt.indexOf("=== Predictions on test set ===");
            if (idx >= 0) {
                int endIdx = txt.indexOf("=== Evaluation on test set ===", idx);
                outText.setCaretPosition(endIdx > idx ? endIdx : idx);
                try {
                    Rectangle r = outText.modelToView2D(idx).getBounds();
                    outText.scrollRectToVisible(new Rectangle(0, r.y, 10, 500));
                } catch (Exception ignored) {}
            }
            frame.validate();
            frame.repaint();
        });
        Thread.sleep(300);
        SwingUtilities.invokeAndWait(() -> {
            try {
                BufferedImage img = new BufferedImage(frame.getWidth(), frame.getHeight(), BufferedImage.TYPE_INT_RGB);
                Graphics2D g2 = img.createGraphics();
                frame.paintAll(g2);
                g2.dispose();
                ImageIO.write(img, "png", new File("D:\\Antigravity\\数据挖掘实验4\\screenshots\\08_iris_prediction_result.png"));
            } catch (Exception e) { e.printStackTrace(); }
        });
        System.out.println("Updated 08_iris_prediction_result.png");
        System.exit(0);
    }
}
