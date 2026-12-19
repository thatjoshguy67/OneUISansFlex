import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.fonts.Font;
import android.graphics.fonts.FontFamily;
import java.io.File;
import java.io.FileOutputStream;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Render the supplied font off-screen. No Activity, package or system settings required. */
public final class AndroidFontProof {
    private final Typeface font;
    private final Bitmap bitmap = Bitmap.createBitmap(1080, 1480, Bitmap.Config.ARGB_8888);
    private final Canvas canvas = new Canvas(bitmap);

    private AndroidFontProof(String path) {
        font = new Typeface.Builder(path).build();
        if (font == null) throw new AssertionError("Could not open font");
        canvas.drawColor(0xfff3f5fa);
    }

    private Paint face(float size, String axes, String features) {
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
        paint.setTypeface(font);
        paint.setTextSize(size);
        paint.setColor(0xff171923);
        if (!paint.setFontVariationSettings(axes)) throw new AssertionError(axes);
        paint.setFontFeatureSettings(features);
        return paint;
    }

    private void line(String text, int baseline, int px, String axes) {
        Paint paint = face(px, axes, null);
        if (paint.measureText(text) > bitmap.getWidth() - 112) throw new AssertionError(text);
        canvas.drawText(text, 56, baseline, paint);
    }

    private void render() {
        line("One UI Sans Flex", 120, 88, "'wght' 690, 'ROND' 58");
        line("09:41", 309, 176, "'wght' 350, 'wdth' 96, 'opsz' 90");
        line("Settings", 425, 70, "'wght' 660, 'opsz' 22");
        line("Connected devices", 525, 49, "'wght' 480, 'opsz' 14");
        line("Bluetooth, Smart View and Quick Share", 586, 37, "'wght' 400, 'opsz' 10");
        line("Αναζήτηση    Система    Перевірка", 674, 43, "'wght' 420, 'opsz' 12");
        line("ffȉ ffǐ ffĭ ffĩ ffī “ĭ Tȉ", 805, 89, "'wght' 400, 'opsz' 18");
        String dense = "'wght' 900, 'wdth' 80, 'ital' 1, 'GRAD' 75, 'opsz' 144";
        line("QX QA Q/ f»   ЕЛ ДЛ", 927, 87, dense);
        canvas.drawText("xx kx ax xa  1/2 3/4", 56, 1043, face(93, dense, "'smcp' 1, 'frac' 1"));
        for (int old = 0; old < 2; old++) {
            Paint p = face(90, "'wght' 400, 'opsz' 144", "'tnum' 1, 'onum' " + old);
            String digits = "0123456789";
            float[] widths = new float[10];
            p.getTextWidths(digits, widths);
            for (float width : widths) {
                if (width <= 0 || width != widths[0]) throw new AssertionError("Uneven figures");
            }
            System.out.println("Tabular old-style=" + old + " advance=" + widths[0]);
            canvas.drawText(digits, 56, 1187 + old * 113, p);
        }
        String text = "Settings 0123456789";
        float low = face(54, "'GRAD' -75", null).measureText(text);
        float high = face(54, "'GRAD' 75", null).measureText(text);
        float narrow = face(54, "'wdth' 80", null).measureText(text);
        float wide = face(54, "'wdth' 125", null).measureText(text);
        System.out.println("Grade " + low + " " + high + ", width " + narrow + " " + wide);
        if (low != high || narrow >= wide) throw new AssertionError("Unexpected axis metrics");
        line(text, 1410, 54, "'wdth' 125");
    }

    public static void main(String[] args) throws Exception {
        // A standalone app_process has no Application startup. Populate
        // its in-memory fallback map solely from the supplied font. These
        // framework methods only initialize this VM, never system settings.
        FontFamily family = new FontFamily.Builder(new Font.Builder(new File(args[0])).build()).build();
        Map<String, FontFamily[]> families = new HashMap<>();
        for (String name : new String[]{"sans-serif", "serif", "monospace", "system-ui"}) {
            families.put(name, new FontFamily[]{family});
        }
        Map<String, Typeface> faces = new HashMap<>();
        Typeface.class.getMethod("initSystemDefaultTypefaces", Map.class, List.class, Map.class)
                .invoke(null, families, Collections.emptyList(), faces);
        Typeface.class.getMethod("setSystemFontMap", Map.class).invoke(null, faces);
        AndroidFontProof proof = new AndroidFontProof(args[0]);
        proof.render();
        try (FileOutputStream out = new FileOutputStream(args[1])) {
            if (!proof.bitmap.compress(Bitmap.CompressFormat.PNG, 100, out)) throw new AssertionError();
        }
    }
}
