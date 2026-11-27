import android.content.ClipData;
import android.os.IBinder;
import java.lang.reflect.Method;

/**
 * Sets the Android system primary clipboard via IClipboard binder reflection.
 * Avoids character loss caused by `adb shell input text` under CJK IMEs.
 */
public class ClipSet {
    public static void main(String[] args) throws Exception {
        String text = args.length > 0 ? args[0] : "";
        Class<?> sm = Class.forName("android.os.ServiceManager");
        IBinder binder = (IBinder) sm.getMethod("getService", String.class).invoke(null, "clipboard");
        Class<?> stub = Class.forName("android.content.IClipboard$Stub");
        Object svc = stub.getMethod("asInterface", IBinder.class).invoke(null, binder);
        ClipData clip = ClipData.newPlainText("bp", text);

        for (Method m : svc.getClass().getMethods()) {
            if (!"setPrimaryClip".equals(m.getName())) {
                continue;
            }
            Class<?>[] pt = m.getParameterTypes();
            Object[] call = new Object[pt.length];
            boolean firstStringAssigned = false;
            for (int i = 0; i < pt.length; i++) {
                if (pt[i] == ClipData.class) {
                    call[i] = clip;
                } else if (pt[i] == String.class) {
                    call[i] = !firstStringAssigned ? "com.android.shell" : null;
                    firstStringAssigned = true;
                } else if (pt[i] == int.class) {
                    call[i] = 0;
                } else {
                    call[i] = null;
                }
            }
            m.invoke(svc, call);
            System.out.println("CLIP_OK:len=" + text.length());
            return;
        }
        throw new RuntimeException("IClipboard.setPrimaryClip method not found");
    }
}
