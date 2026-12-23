import weka.clusterers.SimpleKMeans;
import weka.core.Instances;
import weka.core.converters.ArffLoader;
import weka.filters.Filter;
import weka.filters.unsupervised.attribute.Remove;
import weka.gui.GenericObjectEditor;
import weka.gui.explorer.ClustererPanel;
import weka.gui.explorer.Explorer;
import weka.gui.visualize.VisualizePanel;

import javax.imageio.ImageIO;
import javax.swing.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.HashSet;
import java.util.Set;

public class FixClusterVis {
    private static Object getField(Object obj, String name) throws Exception {
        Class<?> cls = obj.getClass();
        while (cls != null) {
            try { Field f = cls.getDeclaredField(name); f.setAccessible(true); return f.get(obj); }
            catch (NoSuchFieldException e) { cls = cls.getSuperclass(); }
        }
        throw new NoSuchFieldException(name);
    }
    public static void main(String[] args) throws Exception {
        UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        ArffLoader loader = new ArffLoader();
        loader.setFile(new File("c:\\Users\\25091\\Desktop\\数据挖掘\\实验3\\bank-data.arff"));
        Instances raw = loader.getDataSet();
        Remove rem = new Remove();
        rem.setAttributeIndices("1");
        rem.setInputFormat(raw);
        Instances data = Filter.useFilter(raw, rem);

        Explorer explorer = new Explorer();
        JFrame frame = new JFrame("Weka Explorer");
        frame.getContentPane().add(explorer, BorderLayout.CENTER);
        SwingUtilities.invokeAndWait(() -> {
            explorer.getPreprocessPanel().setInstances(data);
            explorer.getTabbedPane().setSelectedIndex(2);
            frame.setSize(1120, 760);
            frame.setVisible(true);
        });
        Thread.sleep(300);

        @SuppressWarnings("unchecked")
        java.util.Vector<Explorer.ExplorerPanel> panels = (java.util.Vector<Explorer.ExplorerPanel>) getField(explorer, "m_Panels");
        ClustererPanel clp = (ClustererPanel) panels.stream().filter(p -> p instanceof ClustererPanel).findFirst().get();
        GenericObjectEditor clEd = (GenericObjectEditor) getField(clp, "m_ClustererEditor");
        JRadioButton trainBut = (JRadioButton) getField(clp, "m_TrainBut");
        JButton startBtn = (JButton) getField(clp, "m_StartBut");

        SimpleKMeans km = new SimpleKMeans();
        km.setNumClusters(4); km.setSeed(10); km.setMaxIterations(500);
        SwingUtilities.invokeAndWait(() -> {
            clEd.setValue(km);
            trainBut.doClick();
            startBtn.doClick();
        });
        for (int i = 0; i < 200; i++) {
            final boolean[] ok = new boolean[1];
            SwingUtilities.invokeAndWait(() -> ok[0] = startBtn.isEnabled());
            if (ok[0]) break;
            Thread.sleep(150);
        }
        Thread.sleep(300);

        Set<Window> before = new HashSet<>();
        for (Window w : Window.getWindows()) if (w.isVisible()) before.add(w);
        VisualizePanel vp = (VisualizePanel) getField(clp, "m_CurrentVis");
        Method visM = ClustererPanel.class.getDeclaredMethod("visualizeClusterAssignments", VisualizePanel.class);
        visM.setAccessible(true);
        SwingUtilities.invokeAndWait(() -> {
            try { visM.invoke(clp, vp); } catch (Exception e) { e.printStackTrace(); }
        });
        Thread.sleep(400);
        JFrame visFrame = null;
        for (Window w : Window.getWindows()) {
            if (w instanceof JFrame && w.isVisible() && !before.contains(w)) { visFrame = (JFrame) w; break; }
        }
        final JFrame vf = visFrame;
        SwingUtilities.invokeAndWait(() -> {
            try {
                // 0=Instance_number, 1=age, 2=sex, 3=region, 4=income, ..., 12=Cluster
                vp.setXIndex(4); // income
                vp.setYIndex(1); // age
                vf.setSize(920, 660);
                vf.validate();
                vf.repaint();
            } catch (Exception e) { e.printStackTrace(); }
        });
        Thread.sleep(400);
        SwingUtilities.invokeAndWait(() -> {
            try {
                BufferedImage img = new BufferedImage(vf.getWidth(), vf.getHeight(), BufferedImage.TYPE_INT_RGB);
                Graphics2D g2 = img.createGraphics();
                vf.paintAll(g2);
                g2.dispose();
                ImageIO.write(img, "png", new File("D:\\Antigravity\\数据挖掘实验3\\screenshots\\11_bank_cluster_visualize.png"));
            } catch (Exception e) { e.printStackTrace(); }
        });
        System.out.println("Fixed 11_bank_cluster_visualize.png");
        System.exit(0);
    }
}
