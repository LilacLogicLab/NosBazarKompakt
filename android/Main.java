package io.github.lilaclogiclab.nosbazarkompakt;
import android.app.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import android.webkit.*;
import android.net.Uri;
import java.io.*;
import java.util.*;

public class Main extends Activity {
 final WebView[] pages=new WebView[4];
 final TextView[] tabs=new TextView[4];
 final String[] paths={"/en/bazar","/en/terminal","","/en/bazar"};
 LinearLayout filters; FrameLayout panel; TextView status; int index;
 String asset(String file){
  try(InputStream in=getAssets().open(file);Scanner s=new Scanner(in,"UTF-8")){return s.useDelimiter("\\A").next();}
  catch(Exception e){throw new IllegalStateException(e);}
 }
 int dp(int x){return Math.round(x*getResources().getDisplayMetrics().density);}
 public void onCreate(Bundle b){
  super.onCreate(b);
  LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setBackgroundColor(0xff101b2a);
  root.setOnApplyWindowInsetsListener((v,i)->{v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;});
  LinearLayout nav=new LinearLayout(this);root.addView(nav,-1,dp(48));
  String[] names={"Bazaar","Speaker","Journal","24h","↻"};
  for(int j=0;j<5;j++){
   final int k=j;TextView t=new TextView(this);t.setGravity(17);t.setText(names[j]);t.setTextSize(j==4?24:13);t.setTextColor(0xff69dfca);
   nav.addView(t,new LinearLayout.LayoutParams(j==4?dp(48):0,-1,j==4?0:1));
   if(j<4){tabs[j]=t;t.setOnClickListener(v->select(k));}
   else{t.setContentDescription("Refresh");t.setOnClickListener(v->{if(index!=2)pages[index].loadUrl("https://www.nostar.fr"+paths[index]);});}
  }
  filters=new LinearLayout(this);root.addView(filters,-1,dp(46));
  for(int j=0;j<2;j++){
   final int k=j;
   TextView button=new TextView(this);button.setText(k==0?"Shell filters":"SP perfection");button.setTextSize(16);button.setGravity(17);
   button.setBackgroundColor(0xff203650);button.setTextColor(k==0?0xff76ebd3:0xffe1caff);
   LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,1);lp.setMargins(dp(3),dp(3),dp(3),dp(1));filters.addView(button,lp);
   button.setOnClickListener(v->pages[0].evaluateJavascript("window.llOpen ? window.llOpen("+k+") : false",r->{
    if(!"true".equals(r))status.setText("Waiting for Nostar  ·  Retry when loaded");
    else status.setText(k==0?"Shell  ·  Pick effects, then Confirm":"Specialist  ·  Search cards, then Apply");
   }));
  }
  status=new TextView(this);status.setTextColor(0xffacc2da);status.setGravity(17);status.setTextSize(12);root.addView(status,-1,dp(25));
  panel=new FrameLayout(this);root.addView(panel,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);select(0);
 }
 boolean allowed(Uri u,int k){return k!=2 && "https".equals(u.getScheme())&&("www.nostar.fr".equals(u.getHost())||"nostar.fr".equals(u.getHost()))&&paths[k].equals(u.getPath())&&u.getPort()==-1;}
 void inject(WebView v){v.evaluateJavascript(asset("start.js")+"\n;"+asset("mobile.js")+"\n;"+asset("filters.js")+"\n;"+asset("speaker.js")+(v==pages[3]?"\n;"+asset("movers.js"):"")+"\n;!!document.querySelector('style[data-compact]')",result->{if("true".equals(result))v.setAlpha(1f);});}
 void select(int k){
  index=k;filters.setVisibility(k==0?0:8);
  for(int i=0;i<4;i++){tabs[i].setBackgroundColor(i==k?0xff65dec9:0xff101b2a);tabs[i].setTextColor(i==k?0xff101b2a:0xffeffaff);if(pages[i]!=null)pages[i].setVisibility(i==k?0:8);}
  status.setText(k==2?"On this device only":"Nostar.fr  ·  Pinch to zoom");
  if(pages[k]!=null)return;
  WebView w=pages[k]=new WebView(this);panel.addView(w,-1,-1);w.setBackgroundColor(0xff101b2a);
  WebSettings s=w.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setBuiltInZoomControls(true);s.setDisplayZoomControls(false);s.setUseWideViewPort(true);s.setLoadWithOverviewMode(true);s.setSupportMultipleWindows(true);
  CookieManager.getInstance().setAcceptThirdPartyCookies(w,false);
  w.setWebChromeClient(new WebChromeClient(){
   public boolean onJsAlert(WebView v,String url,String msg,JsResult r){r.cancel();return true;}
   public boolean onJsConfirm(WebView v,String url,String msg,JsResult r){r.cancel();return true;}
   public boolean onJsPrompt(WebView v,String url,String msg,String d,JsPromptResult r){r.cancel();return true;}
  });
  if(k!=2)w.setAlpha(0f);
  w.setWebViewClient(new WebViewClient(){
   public void onPageStarted(WebView v,String url,android.graphics.Bitmap icon){
    if(k!=2){v.setAlpha(0f);if(index==k)status.setText("Loading…");}
   }
   public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return !allowed(r.getUrl(),k);}
   public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
    String h=r.getUrl().getHost();
    if(k==2||h!=null&&h.matches(".*(doubleclick|googlesyndication|googleadservices|googletagmanager|google-analytics|adservice|adnxs).*"))return new WebResourceResponse("text/plain","utf-8",new ByteArrayInputStream(new byte[0]));
    return null;
   }
   public void onPageCommitVisible(WebView v,String url){if(allowed(Uri.parse(url),k))inject(v);}
   public void onPageFinished(WebView v,String url){
    if(!allowed(Uri.parse(url),k))return;
    inject(v);
    v.postDelayed(()->{if(index==k)v.evaluateJavascript("!!document.querySelector('style[data-compact]')",r->{if(index==k)status.setText("true".equals(r)?"Nostar.fr  ·  Pinch to zoom":"Nostar unavailable  ·  Tap ↻ to retry");});},6000);
   }
   public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&index==k)status.setText("Connection failed  ·  Tap ↻ to retry");}
  });
  if(k==2)w.loadDataWithBaseURL("https://journal.invalid/",asset("journal.html"),"text/html","UTF-8",null);
  else w.loadUrl("https://www.nostar.fr"+paths[k]+(k==3?"?serveur=Dragonveil":""));
 }
 protected void onDestroy(){for(WebView w:pages)if(w!=null){panel.removeView(w);w.destroy();}super.onDestroy();}
}
