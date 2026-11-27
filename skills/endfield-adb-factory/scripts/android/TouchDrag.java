import android.os.IBinder;
import android.os.SystemClock;
import android.view.InputDevice;
import android.view.MotionEvent;
import java.lang.reflect.Method;

/**
 * Injects a single-stream touch gesture (ACTION_DOWN -> hold -> ACTION_MOVE -> ACTION_UP)
 * via IInputManager while preserving downTime across all events.
 * Enables reliable box-selection and pipe endpoint dragging on Android 10-16.
 */
public class TouchDrag {
    private static void inject(Object svc, Method m, MotionEvent ev) throws Exception {
        ev.setSource(InputDevice.SOURCE_TOUCHSCREEN);
        Class<?>[] pt = m.getParameterTypes();
        if (pt.length == 2) {
            m.invoke(svc, ev, 2); // INJECT_INPUT_EVENT_MODE_WAIT_FOR_FINISH
        } else {
            m.invoke(svc, ev, 2, 0);
        }
        ev.recycle();
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 4) {
            throw new IllegalArgumentException("Usage: TouchDrag x1 y1 x2 y2 [holdMs] [moveMs]");
        }
        float x1 = Float.parseFloat(args[0]);
        float y1 = Float.parseFloat(args[1]);
        float x2 = Float.parseFloat(args[2]);
        float y2 = Float.parseFloat(args[3]);
        long holdMs = args.length > 4 ? Long.parseLong(args[4]) : 300;
        long moveMs = args.length > 5 ? Long.parseLong(args[5]) : 450;

        Class<?> sm = Class.forName("android.os.ServiceManager");
        IBinder binder = (IBinder) sm.getMethod("getService", String.class).invoke(null, "input");
        Class<?> stub = Class.forName("android.hardware.input.IInputManager$Stub");
        Object svc = stub.getMethod("asInterface", IBinder.class).invoke(null, binder);

        Method injectMethod = null;
        for (Method m : svc.getClass().getMethods()) {
            if ("injectInputEvent".equals(m.getName())) {
                injectMethod = m;
                break;
            }
        }
        if (injectMethod == null) {
            throw new RuntimeException("IInputManager.injectInputEvent method not found");
        }

        long downTime = SystemClock.uptimeMillis();
        inject(svc, injectMethod, MotionEvent.obtain(downTime, downTime, MotionEvent.ACTION_DOWN, x1, y1, 0));
        if (holdMs > 0) {
            Thread.sleep(holdMs);
        }

        int steps = Math.max(4, (int) (moveMs / 25));
        for (int i = 1; i <= steps; i++) {
            float t = (float) i / steps;
            float cx = x1 + (x2 - x1) * t;
            float cy = y1 + (y2 - y1) * t;
            inject(svc, injectMethod, MotionEvent.obtain(downTime, SystemClock.uptimeMillis(), MotionEvent.ACTION_MOVE, cx, cy, 0));
            Thread.sleep(25);
        }
        inject(svc, injectMethod, MotionEvent.obtain(downTime, SystemClock.uptimeMillis(), MotionEvent.ACTION_UP, x2, y2, 0));
        System.out.println("TOUCHDRAG_OK");
    }
}
