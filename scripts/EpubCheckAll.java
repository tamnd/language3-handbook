import com.adobe.epubcheck.tool.EpubChecker;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Stream;

/** Check many EPUB files with EPUBCheck in one process. This is much faster than one process for each file. */
class EpubCheckAll {
    static int check(String file) {
        int code = new EpubChecker().run(new String[] {file, "--failonwarnings", "--quiet"});
        if (code != 0) System.err.println("epubcheck: " + file + " has errors or warnings");
        return code;
    }

    public static void main(String[] files) throws Exception {
        var pool = Executors.newFixedThreadPool(Runtime.getRuntime().availableProcessors());
        List<Callable<Integer>> work = Stream.of(files).<Callable<Integer>>map(f -> () -> check(f)).toList();
        int bad = 0;
        for (Future<Integer> f : pool.invokeAll(work)) if (f.get() != 0) bad++;
        pool.shutdown();
        System.exit(bad == 0 ? 0 : 1);
    }
}
