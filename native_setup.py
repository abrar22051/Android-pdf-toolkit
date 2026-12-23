# Adds a small "save to device" helper (no Java knowledge needed) and sets the app version.
import os, re
PK = 'android/app/src/main/java/com/pdfmodulator/app/'
def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(txt)

w(PK + 'MainActivity.java', '''package com.pdfmodulator.app;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;
public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(PdfSaverPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
''')

w(PK + 'PdfSaverPlugin.java', '''package com.pdfmodulator.app;
import android.app.Activity;
import android.content.ContentResolver;
import android.content.Intent;
import android.net.Uri;
import android.provider.DocumentsContract;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

@CapacitorPlugin(name = "PdfSaver")
public class PdfSaverPlugin extends Plugin {
    private static void copy(InputStream in, OutputStream out) throws IOException {
        byte[] b = new byte[65536];
        int n;
        while ((n = in.read(b)) > 0) out.write(b, 0, n);
        out.flush();
    }

    /** "Save as..." - the system file dialog lets the user pick folder and name. */
    @PluginMethod
    public void save(PluginCall call) {
        Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("application/pdf");
        i.putExtra(Intent.EXTRA_TITLE, call.getString("name", "output.pdf"));
        startActivityForResult(call, i, "saveResult");
    }

    @ActivityCallback
    private void saveResult(PluginCall call, ActivityResult result) {
        if (call == null) return;
        if (result.getResultCode() != Activity.RESULT_OK || result.getData() == null || result.getData().getData() == null) {
            call.reject("cancelled");
            return;
        }
        Uri uri = result.getData().getData();
        try (InputStream in = new FileInputStream(new File(call.getString("src")));
             OutputStream out = getContext().getContentResolver().openOutputStream(uri)) {
            copy(in, out);
        } catch (Exception e) {
            call.reject("Could not save: " + e.getMessage());
            return;
        }
        JSObject r = new JSObject();
        r.put("uri", uri.toString());
        call.resolve(r);
    }

    /** Pick a folder once, then save many files into it. */
    @PluginMethod
    public void pickFolder(PluginCall call) {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        startActivityForResult(call, i, "folderResult");
    }

    @ActivityCallback
    private void folderResult(PluginCall call, ActivityResult result) {
        if (call == null) return;
        if (result.getResultCode() != Activity.RESULT_OK || result.getData() == null || result.getData().getData() == null) {
            call.reject("cancelled");
            return;
        }
        Uri tree = result.getData().getData();
        try {
            getContext().getContentResolver().takePersistableUriPermission(tree,
                Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
        } catch (Exception ignored) { }
        JSObject r = new JSObject();
        r.put("tree", tree.toString());
        call.resolve(r);
    }

    @PluginMethod
    public void saveToFolder(PluginCall call) {
        try {
            Uri tree = Uri.parse(call.getString("tree"));
            Uri parent = DocumentsContract.buildDocumentUriUsingTree(tree, DocumentsContract.getTreeDocumentId(tree));
            ContentResolver cr = getContext().getContentResolver();
            Uri doc = DocumentsContract.createDocument(cr, parent, "application/pdf", call.getString("name", "output.pdf"));
            if (doc == null) {
                call.reject("Could not create the file in that folder");
                return;
            }
            try (InputStream in = new FileInputStream(new File(call.getString("src")));
                 OutputStream out = cr.openOutputStream(doc)) {
                copy(in, out);
            }
            JSObject r = new JSObject();
            r.put("uri", doc.toString());
            call.resolve(r);
        } catch (Exception e) {
            call.reject("Could not save: " + e.getMessage());
        }
    }
}
''')

ver = open('version.txt').read().strip() if os.path.exists('version.txt') else '1.0'
gp = 'android/app/build.gradle'
g = open(gp).read()
g = re.sub(r'versionCode\s+\d+', 'versionCode ' + os.environ.get('RUN_NUM', '1'), g, count=1)
g = re.sub(r'versionName\s+"[^"]*"', 'versionName "' + ver + '"', g, count=1)
open(gp, 'w').write(g)
print('native helper written; version', ver)
