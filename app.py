import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="OTC Candle Signal Demo", page_icon="📊", layout="centered")

st.title("📊 OTC Candle Signal — Demo")
st.caption("৩০ সেকেন্ডের ক্যান্ডেল | প্রতি ১০ সেকেন্ডে বিশ্লেষণের সেটিং")
st.warning(
    "এটি এখন ডেমো সংস্করণ। Quotex OTC-এর লাইভ ডেটার সঙ্গে সংযুক্ত নয়। "
    "CSV ডেটা দিলে সেটি বিশ্লেষণ করবে; কোনো লাভ বা নির্ভুলতার নিশ্চয়তা নেই।"
)

st.subheader("১) OTC ক্যান্ডেলের CSV দিন")
st.write("CSV-তে অন্তত `close` কলাম থাকতে হবে। চাইলে `open`, `high`, `low` কলামও দিন।")
uploaded = st.file_uploader("CSV ফাইল নির্বাচন করুন", type=["csv"])

def analyze(df):
    close = pd.to_numeric(df["close"], errors="coerce").dropna()
    if len(close) < 25:
        st.error("বিশ্লেষণের জন্য অন্তত ২৫টি বৈধ close price দরকার।")
        return
    ema9 = close.ewm(span=9, adjust=False).mean()
    ema21 = close.ewm(span=21, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = -delta.clip(upper=0).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    last_rsi = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else 50.0
    last_price = float(close.iloc[-1])

    if ema9.iloc[-1] > ema21.iloc[-1] and last_rsi < 70:
        signal, detail = "CALL", "EMA 9 উপরে EMA 21; RSI অতিরিক্ত উচ্চ নয়।"
    elif ema9.iloc[-1] < ema21.iloc[-1] and last_rsi > 30:
        signal, detail = "PUT", "EMA 9 নিচে EMA 21; RSI অতিরিক্ত নিম্ন নয়।"
    else:
        signal, detail = "WAIT", "নিয়মগুলো একমত নয়; অপেক্ষা করাই ডেমো সিদ্ধান্ত।"

    st.subheader("২) ডেমো বিশ্লেষণ")
    st.metric("সিগন্যাল", signal)
    c1, c2 = st.columns(2)
    c1.metric("শেষ Close", f"{last_price:.6f}")
    c2.metric("RSI 14", f"{last_rsi:.1f}")
    st.write(detail)
    st.caption("এটি সাধারণ EMA/RSI নিয়ম—প্রশিক্ষিত AI নয় এবং ভবিষ্যৎ ক্যান্ডেল নিশ্চিতভাবে বলে না।")

if uploaded is not None:
    try:
        data = pd.read_csv(uploaded)
        if "close" not in data.columns:
            st.error("CSV-তে `close` নামে একটি কলাম পাওয়া যায়নি।")
        else:
            st.dataframe(data.tail(10), use_container_width=True)
            analyze(data)
    except Exception as exc:
        st.error(f"CSV পড়তে সমস্যা হয়েছে: {exc}")
else:
    st.info("প্রথমে OTC ক্যান্ডেলের CSV আপলোড করুন। লাইভ OTC সিগন্যাল এখনো চালু নয়।")

st.divider()
st.caption("সতর্কতা: ডেমোতে পাওয়া CALL/PUT-কে বাস্তব অ্যাকাউন্টে ব্যবহার করবেন না। আগে ডেমোতে পরীক্ষা করুন।")
