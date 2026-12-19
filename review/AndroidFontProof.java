import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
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
    private final Bitmap bitmap = Bitmap.createBitmap(1080, 3260, Bitmap.Config.ARGB_8888);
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

    private void checkWidths() {
        float previous = 0;
        for (int width : new int[]{60, 80, 100, 125, 151}) {
            String axes = "'wdth' " + width + ", 'wght' 650, 'opsz' 12, 'ROND' 50";
            String sample = "Followers +68   Тё дЛ  ϊΤ";
            float low = face(54, axes + ", 'GRAD' -75", null).measureText(sample);
            float high = face(54, axes + ", 'GRAD' 75", null).measureText(sample);
            System.out.println("Width " + width + " grade extremes " + low + " " + high);
            if (low != high || low <= previous) throw new AssertionError(axes);
            previous = low;
            for (int old = 0; old < 2; old++) {
                Paint paint = face(54, axes, "'tnum' 1, 'onum' " + old);
                if (paint.measureText("11:11") != paint.measureText("20:48"))
                    throw new AssertionError("Tabular time " + axes);
            }
        }
        for (int width : new int[]{60, 100, 125, 151}) {
            Paint p = face(96, "'wdth' " + width, "'frac' 1");
            if (p.measureText("1/32") != p.measureText("3/32")
                    || p.measureText("1/1000") != p.measureText("3/1000"))
                throw new AssertionError("Fraction widths " + width);
            if (p.measureText("1 234") != p.measureText("1 234")
                    || p.measureText("1 234") <= p.measureText("1 234"))
                throw new AssertionError("Space widths " + width);
        }
        for (String sample : new String[]{"½", "3/16", "²", "₂"}) {
            float classic = face(96, "'wdth' 125", "'frac' 1").measureText(sample);
            float expanded = face(96, "'wdth' 151", "'frac' 1").measureText(sample);
            System.out.println(sample + " wide " + classic + " expanded " + expanded);
            if (classic >= expanded) throw new AssertionError(sample);
        }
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

        Paint caps = face(58, "'wght' 540", "'smcp' 1");
        String typed = "office file waffle off flow";
        String pasted = "oﬃce ﬁle waﬄe oﬀ ﬂow";
        if (caps.measureText(typed) != caps.measureText(pasted)) throw new AssertionError("small caps");
        canvas.drawText(typed, 56, 1510, caps);
        canvas.drawText(pasted, 56, 1580, caps);
        line("«loď»  «cieľ»  [Î]   “idő”", 1680, 72, "'wght' 780");
        canvas.drawText("puffy  taffy  fluffy", 56, 1780, face(76, dense, null));
        Paint ids = face(66, "'wght' 550", "'zero' 1, 'ss01' 1, 'tnum' 1");
        canvas.drawText("Il1   O0   01:10   19:40", 56, 1870, ids);
        if (ids.measureText("01:10") != ids.measureText("19:40")) throw new AssertionError("tabular");
        String accented = "Ắ Ẵ Ể Ễ Ổ Ỗ H́";
        Paint accents = face(64, "'wght' 900, 'opsz' 8, 'GRAD' 75", null);
        Rect bounds = new Rect();
        accents.getTextBounds(accented, 0, accented.length(), bounds);
        Paint.FontMetricsInt metrics = accents.getFontMetricsInt();
        System.out.println("Mark ink " + bounds + " vs " + metrics);
        if (bounds.top < metrics.top || bounds.bottom > metrics.bottom)
            throw new AssertionError("Accent outside padded line");
        canvas.drawText(accented + " ĵ̣ q̣", 56, 1970, accents);
        for (int size = 10; size <= 16; size += 2) {
            Paint p = face(size, "'wght' 550, 'opsz' " + size, null);
            canvas.drawText("Good morning   Bluetooth   09:46   69%", 710, 1920 + (size-10)*14, p);
        }
        line("Followers +68    acges 23569", 2120, 82, "'wdth' 60, 'wght' 400, 'opsz' 8");
        for (int size = 10; size <= 16; size += 2) {
            String axes = "'wdth' 60, 'wght' 650, 'opsz' " + size;
            line("Notification   file   Il1   ace   09:46    Αναζήτηση    Система    Перевірка",
                    2155 + (size - 10) * 13, size, axes);
        }
        line("Θα ρσ φθ   Ф б в ю Л   Тё дЛ", 2330, 80, dense);
        line("Open a new window · 1234567890", 2420, 46, "'wdth' 125");
        line("½  ⅓  x²  H₂O", 2500, 58, "'wdth' 125");
        line("½  ⅓  x²  H₂O", 2580, 58, "'wdth' 151");
        line("← → ↔ ✓ ✗ ★ ☆ ♥ ⋯", 2670, 76, "'wght' 450, 'ROND' 60");
        line("Œuvre  § 12  Æsir", 2750, 56, "'wdth' 151");
        canvas.drawText("1/32   3/32   1/1000   ½", 56, 2825, face(64, "'wdth' 100", "'frac' 1"));
        line("Followers +68   age 689   Тё Ґё", 2910, 59, "'wdth' 60, 'wght' 900, 'ROND' 100, 'opsz' 8");
        line("6 9 68", 3210, 300, "'wdth' 60, 'wght' 900, 'GRAD' 75, 'ROND' 100, 'opsz' 8");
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
        if (args.length > 2 && args[2].equals("metrics")) {
            proof.checkWidths();
            return;
        }
        proof.render();
        try (FileOutputStream out = new FileOutputStream(args[1])) {
            if (!proof.bitmap.compress(Bitmap.CompressFormat.PNG, 100, out)) throw new AssertionError();
        }
    }
}
