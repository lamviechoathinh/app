package com.pcscreenconnect.viewer;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.content.Context;
import android.content.pm.ActivityInfo;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.view.Gravity;
import android.text.InputType;
import android.view.GestureDetector;
import android.view.MotionEvent;
import android.view.ViewConfiguration;

public class MainActivity extends Activity {
    private LinearLayout root, connectPanel;
    private EditText address, pin;
    private WebView web;
    private GestureDetector gestureDetector;
    private boolean viewing = false;
    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().setStatusBarColor(Color.rgb(16,24,39));
        getWindow().setNavigationBarColor(Color.BLACK);
        root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL); root.setBackgroundColor(Color.rgb(16,24,39));
        TextView title = new TextView(this); title.setText("PC Screen Connect"); title.setTextColor(Color.WHITE); title.setTextSize(23); title.setGravity(Gravity.CENTER); title.setPadding(0,dp(28),0,dp(8)); root.addView(title);
        TextView sub = new TextView(this); sub.setText("Xem toàn bộ màn hình máy tính từ điện thoại"); sub.setTextColor(0xffb8c5dd); sub.setGravity(Gravity.CENTER); sub.setPadding(0,0,0,dp(20)); root.addView(sub);
        connectPanel = new LinearLayout(this); connectPanel.setOrientation(LinearLayout.VERTICAL); connectPanel.setPadding(dp(20),dp(12),dp(20),dp(12)); root.addView(connectPanel);
        address = field("Địa chỉ PC, ví dụ http://192.168.1.10:8765", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI); connectPanel.addView(address);
        pin = field("Mã PIN 6 chữ số", InputType.TYPE_CLASS_NUMBER); connectPanel.addView(pin);
        Button go = new Button(this); go.setText("KẾT NỐI VÀ TRÌNH CHIẾU"); connectPanel.addView(go);
        TextView hint = new TextView(this); hint.setText("Cùng Wi-Fi: nhập địa chỉ IP hiện trên PC.\nQua Internet: kết nối hai thiết bị vào cùng mạng Tailscale, rồi nhập IP Tailscale của PC."); hint.setTextColor(0xffb8c5dd); hint.setPadding(0,dp(14),0,0); connectPanel.addView(hint);
        web = new WebView(this); web.setBackgroundColor(Color.BLACK); web.getSettings().setJavaScriptEnabled(true); web.getSettings().setDomStorageEnabled(false); web.setWebViewClient(new WebViewClient()); web.setWebChromeClient(new WebChromeClient()); web.setVisibility(View.GONE); root.addView(web,new LinearLayout.LayoutParams(-1,0,1));
        gestureDetector = new GestureDetector(this, new GestureDetector.SimpleOnGestureListener() {
            @Override public boolean onDown(MotionEvent e) { return true; }
            @Override public boolean onDoubleTap(MotionEvent e) { if (viewing) exitViewing(); return viewing; }
        });
        web.setOnTouchListener((v, event) -> gestureDetector.onTouchEvent(event));
        go.setOnClickListener(v -> connect()); setContentView(root);
    }

    private EditText field(String hint, int type) {
        EditText e=new EditText(this); e.setSingleLine(true); e.setTextColor(Color.WHITE); e.setHintTextColor(0xffaab6cf); e.setHint(hint); e.setInputType(type); e.setPadding(dp(12),dp(10),dp(12),dp(10)); e.setBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff6f8fcf));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(54)); lp.bottomMargin=dp(12); e.setLayoutParams(lp); return e;
    }

    private void connect() {
        String base=address.getText().toString().trim(); String code=pin.getText().toString().trim();
        if (!(base.startsWith("http://") || base.startsWith("https://"))) { Toast.makeText(this,"Địa chỉ phải bắt đầu bằng http:// hoặc https://",Toast.LENGTH_LONG).show(); return; }
        if (!code.matches("[0-9]{6}")) { Toast.makeText(this,"PIN phải gồm 6 chữ số",Toast.LENGTH_LONG).show(); return; }
        ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(pin.getWindowToken(),0);
        connectPanel.setVisibility(View.GONE); web.setVisibility(View.VISIBLE);
        viewing = true;
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE);
        enterImmersiveMode();
        String url=base.replaceAll("/+$","") + "/?pin=" + code + "&appview=1";
        web.loadUrl(url);
    }

    private void enterImmersiveMode() {
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            | View.SYSTEM_UI_FLAG_FULLSCREEN
            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
        );
    }

    private void exitViewing() {
        viewing = false;
        web.stopLoading();
        web.loadUrl("about:blank");
        web.setVisibility(View.GONE);
        connectPanel.setVisibility(View.VISIBLE);
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_VISIBLE);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
    }

    @Override public void onBackPressed() {
        if (viewing) exitViewing(); else super.onBackPressed();
    }
}
