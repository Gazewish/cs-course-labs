import weka.associations.Apriori;
import weka.clusterers.SimpleKMeans;
import weka.core.Instances;
import weka.core.converters.ArffLoader;
import weka.core.converters.CSVLoader;
import weka.filters.Filter;
import weka.filters.unsupervised.attribute.AddCluster;
import weka.filters.unsupervised.attribute.Remove;
import weka.filters.unsupervised.attribute.RenameNominalValues;
import weka.gui.GenericObjectEditor;
import weka.gui.PropertySheetPanel;
import weka.gui.explorer.AssociationsPanel;
import weka.gui.explorer.ClustererPanel;
import weka.gui.explorer.Explorer;
import weka.gui.explorer.PreprocessPanel;
import weka.gui.visualize.VisualizePanel;

import javax.imageio.ImageIO;
import javax.swing.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.FileWriter;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Set;

public class WekaLab3Runner {

    private static final String SRC_DIR = "c:\\Users\\25091\\Desktop\\数据挖掘\\实验3";
    private static final String DATA_DIR = "D:\\Antigravity\\数据挖掘实验3\\data";
    private static final String SS_DIR = "D:\\Antigravity\\数据挖掘实验3\\screenshots";
    private static final String OUT_DIR = "D:\\Antigravity\\数据挖掘实验3\\output";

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
                System.out.println("Saved: " + out.getAbsolutePath() + " (" + w + "x" + h + ")");
            } catch (Exception ex) {
                ex.printStackTrace();
            }
        });
    }

    private static void saveText(String filename, String content) throws Exception {
        try (FileWriter fw = new FileWriter(new File(OUT_DIR, filename), StandardCharsets.UTF_8)) {
            fw.write(content);
        }
    }

    private static void setExplorerInstances(Explorer explorer, Instances data) throws Exception {
        PreprocessPanel pp = explorer.getPreprocessPanel();
        SwingUtilities.invokeAndWait(() -> pp.setInstances(data));
        Thread.sleep(350);
    }

    private static Instances loadCsv(File f) throws Exception {
        CSVLoader loader = new CSVLoader();
        loader.setSource(f);
        return loader.getDataSet();
    }

    private static Instances loadArff(File f) throws Exception {
        ArffLoader loader = new ArffLoader();
        loader.setFile(f);
        return loader.getDataSet();
    }

    private static <T> T getPanel(Explorer explorer, Class<T> cls) throws Exception {
        @SuppressWarnings("unchecked")
        java.util.Vector<Explorer.ExplorerPanel> panels =
                (java.util.Vector<Explorer.ExplorerPanel>) getField(explorer, "m_Panels");
        for (Explorer.ExplorerPanel p : panels) {
            if (cls.isInstance(p)) return cls.cast(p);
        }
        throw new IllegalStateException("Panel not found: " + cls.getName());
    }

    private static void selectTab(Explorer explorer, int index) throws Exception {
        SwingUtilities.invokeAndWait(() -> explorer.getTabbedPane().setSelectedIndex(index));
        Thread.sleep(300);
    }

    private static void waitButtonEnabled(JButton btn) throws Exception {
        for (int i = 0; i < 400; i++) {
            final boolean[] ok = new boolean[1];
            SwingUtilities.invokeAndWait(() -> ok[0] = btn.isEnabled());
            if (ok[0]) {
                Thread.sleep(300);
                return;
            }
            Thread.sleep(150);
        }
        throw new RuntimeException("Timed out waiting for button");
    }

    private static void captureParamDialog(Object target, String filename) throws Exception {
        JDialog dlg = new JDialog((Frame) null, "weka.gui.GenericObjectEditor", false);
        PropertySheetPanel psp = new PropertySheetPanel();
        psp.setTarget(target);
        dlg.getContentPane().setLayout(new BorderLayout());
        dlg.getContentPane().add(psp, BorderLayout.CENTER);
        JPanel btns = new JPanel(new FlowLayout(FlowLayout.RIGHT));
        btns.add(new JButton("OK"));
        btns.add(new JButton("Cancel"));
        dlg.getContentPane().add(btns, BorderLayout.SOUTH);
        SwingUtilities.invokeAndWait(() -> {
            dlg.pack();
            dlg.setSize(Math.max(dlg.getWidth(), 460), Math.max(dlg.getHeight(), 480));
            dlg.setLocation(220, 120);
            dlg.setVisible(true);
        });
        Thread.sleep(350);
        saveWindowScreenshot(dlg, filename);
        SwingUtilities.invokeAndWait(dlg::dispose);
    }

    private static void scrollTextAreaToAnchor(JTextArea ta, String anchor) throws Exception {
        SwingUtilities.invokeAndWait(() -> {
            String txt = ta.getText();
            int idx = (anchor == null) ? txt.length() : txt.indexOf(anchor);
            if (idx < 0) idx = 0;
            ta.setCaretPosition(idx);
            try {
                Rectangle r = ta.modelToView2D(idx).getBounds();
                ta.scrollRectToVisible(new Rectangle(0, r.y, 10, 500));
            } catch (Exception ignored) {}
        });
        Thread.sleep(250);
    }

    public static void main(String[] args) throws Exception {
        new File(DATA_DIR).mkdirs();
        new File(SS_DIR).mkdirs();
        new File(OUT_DIR).mkdirs();

        UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());

        Explorer explorer = new Explorer();
        JFrame frame = new JFrame("Weka Explorer");
        frame.getContentPane().add(explorer, BorderLayout.CENTER);
        SwingUtilities.invokeAndWait(() -> {
            frame.setSize(1120, 760);
            frame.setLocation(40, 20);
            frame.setVisible(true);
        });
        Thread.sleep(400);

        AssociationsPanel ap = getPanel(explorer, AssociationsPanel.class);
        GenericObjectEditor apEditor = (GenericObjectEditor) getField(ap, "m_AssociatorEditor");
        JButton apStart = (JButton) getField(ap, "m_StartBut");
        JTextArea apOut = (JTextArea) getField(ap, "m_OutText");

        ClustererPanel clp = getPanel(explorer, ClustererPanel.class);
        GenericObjectEditor clEditor = (GenericObjectEditor) getField(clp, "m_ClustererEditor");
        JButton clStart = (JButton) getField(clp, "m_StartBut");
        JRadioButton clTrainBut = (JRadioButton) getField(clp, "m_TrainBut");
        JTextArea clOut = (JTextArea) getField(clp, "m_OutText");

        // ==================== TASK 1: MarketBasket ====================
        Instances mbCsv = loadCsv(new File(SRC_DIR, "MarketBasket.csv"));
        setExplorerInstances(explorer, mbCsv);
        selectTab(explorer, 0);
        saveWindowScreenshot(frame, "01_marketbasket_csv_preprocess.png");

        // Apply RenameNominalValues Yes->1, No->0 directly in PreprocessPanel
        RenameNominalValues rnv = new RenameNominalValues();
        rnv.setOptions(new String[]{"-R", "first-last", "-N", "Yes:1,No:0"});
        GenericObjectEditor filterEd = (GenericObjectEditor) getField(explorer.getPreprocessPanel(), "m_FilterEditor");
        JButton applyBtn = (JButton) getField(explorer.getPreprocessPanel(), "m_ApplyFilterBut");
        SwingUtilities.invokeAndWait(() -> {
            filterEd.setValue(rnv);
            applyBtn.doClick();
        });
        Thread.sleep(600);
        saveWindowScreenshot(frame, "02_marketbasket_rename_01.png");

        Apriori mbApriori = new Apriori();
        mbApriori.setOutputItemSets(true);
        mbApriori.setNumRules(100);
        mbApriori.setLowerBoundMinSupport(0.2);
        mbApriori.setMinMetric(0.8);
        captureParamDialog(mbApriori, "03_marketbasket_apriori_params.png");

        selectTab(explorer, 3);
        SwingUtilities.invokeAndWait(() -> {
            apEditor.setValue(mbApriori);
            apStart.doClick();
        });
        waitButtonEnabled(apStart);
        saveText("task1_marketbasket_apriori.txt", apOut.getText());
        scrollTextAreaToAnchor(apOut, "Generated sets of large itemsets");
        saveWindowScreenshot(frame, "04_marketbasket_apriori_itemsets.png");
        scrollTextAreaToAnchor(apOut, "Best rules found:");
        saveWindowScreenshot(frame, "05_marketbasket_apriori_rules.png");

        // ==================== TASK 2: vote.arff ====================
        Instances voteData = loadArff(new File(SRC_DIR, "vote.arff"));
        setExplorerInstances(explorer, voteData);
        selectTab(explorer, 0);
        saveWindowScreenshot(frame, "06_vote_preprocess.png");

        Apriori voteApriori = new Apriori();
        voteApriori.setNumRules(10);
        voteApriori.setMinMetric(0.9);
        voteApriori.setLowerBoundMinSupport(0.1);
        selectTab(explorer, 3);
        SwingUtilities.invokeAndWait(() -> {
            apEditor.setValue(voteApriori);
            apStart.doClick();
        });
        waitButtonEnabled(apStart);
        saveText("task2_vote_apriori.txt", apOut.getText());
        scrollTextAreaToAnchor(apOut, "Best rules found:");
        saveWindowScreenshot(frame, "07_vote_apriori_result.png");

        // ==================== TASK 3: bank-data.arff ====================
        Instances bankRaw = loadArff(new File(SRC_DIR, "bank-data.arff"));
        setExplorerInstances(explorer, bankRaw);
        selectTab(explorer, 0);
        Remove remId = new Remove();
        remId.setAttributeIndices("1");
        SwingUtilities.invokeAndWait(() -> {
            filterEd.setValue(remId);
            applyBtn.doClick();
        });
        Thread.sleep(600);
        saveWindowScreenshot(frame, "08_bank_preprocess_noid.png");

        SimpleKMeans km = new SimpleKMeans();
        km.setNumClusters(4);
        km.setSeed(10);
        km.setMaxIterations(500);
        captureParamDialog(km, "09_bank_kmeans_params.png");

        selectTab(explorer, 2);
        SwingUtilities.invokeAndWait(() -> {
            clEditor.setValue(km);
            clTrainBut.doClick();
            clStart.doClick();
        });
        waitButtonEnabled(clStart);
        saveText("task3_bank_kmeans_k4.txt", clOut.getText());
        scrollTextAreaToAnchor(clOut, "Final cluster centroids:");
        saveWindowScreenshot(frame, "10_bank_kmeans_result.png");

        // Visualize cluster assignments with X=income (index 3), Y=age (index 0), Colour=Cluster (last)
        Set<Window> before = new HashSet<>();
        for (Window w : Window.getWindows()) {
            if (w.isVisible()) before.add(w);
        }
        VisualizePanel vp = (VisualizePanel) getField(clp, "m_CurrentVis");
        Method visMethod = ClustererPanel.class.getDeclaredMethod("visualizeClusterAssignments", VisualizePanel.class);
        visMethod.setAccessible(true);
        SwingUtilities.invokeAndWait(() -> {
            try {
                visMethod.invoke(clp, vp);
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
        Thread.sleep(500);
        JFrame visFrame = null;
        for (Window w : Window.getWindows()) {
            if (w instanceof JFrame && w.isVisible() && !before.contains(w)) {
                visFrame = (JFrame) w;
                break;
            }
        }
        if (visFrame != null) {
            final JFrame vf = visFrame;
            SwingUtilities.invokeAndWait(() -> {
                try {
                    // bank-data-noid attrs: 0=age, 1=sex, 2=region, 3=income, ..., 11=Cluster
                    vp.setXIndex(3); // income
                    vp.setYIndex(0); // age
                    vf.setSize(920, 660);
                    vf.setLocation(120, 60);
                    vf.validate();
                } catch (Exception e) {
                    e.printStackTrace();
                }
            });
            Thread.sleep(500);
            saveWindowScreenshot(vf, "11_bank_cluster_visualize.png");
            SwingUtilities.invokeAndWait(vf::dispose);
        }

        // Also load bank-data-clustered.arff in Preprocess to show cluster attribute distribution
        Instances bankClustered = loadArff(new File(DATA_DIR, "bank-data-clustered.arff"));
        setExplorerInstances(explorer, bankClustered);
        selectTab(explorer, 0);
        PreprocessPanel pp = explorer.getPreprocessPanel();
        Object attPanel = getField(pp, "m_AttPanel");
        JTable attTable = (JTable) getField(attPanel, "m_Table");
        SwingUtilities.invokeAndWait(() -> {
            int lastRow = attTable.getRowCount() - 1;
            attTable.setRowSelectionInterval(lastRow, lastRow);
        });
        Thread.sleep(400);
        saveWindowScreenshot(frame, "12_bank_addcluster_preprocess.png");

        SwingUtilities.invokeAndWait(frame::dispose);
        System.out.println("LAB 3 ALL SCREENSHOTS DONE");
        System.exit(0);
    }
}
