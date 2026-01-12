import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
import time
from datetime import datetime

# デザイン設定（あなたの好みの色を反映）
ALERT_COLOR = "#47ffd1"
st.set_page_config(page_title="ThinkPad 監視パネル", layout="wide")

# カスタムCSS（ちかちかしない、暗くならない設定）
st.markdown(f"""
    <style>
    [data-testid="stAppViewContainer"] {{ background-color: #020617; color: #f8fafc; }}
    .stMarkdown {{ color: #f8fafc; }}
    .card {{
        background-color: #1e293b;
        padding: 20px;
        border-radius: 10px;
        border: 2px solid #334155;
        margin-bottom: 10px;
        min-height: 150px;
    }}
    .super {{ border: 2px solid #3b82f6; background-color: #0f172a; }}
    .amazon {{ border-left: 8px solid #ff9900; }}
    .count {{ font-size: 40px; font-weight: 900; color: #ffffff; margin: 10px 0; }}
    .alert {{ border: 3px solid {ALERT_COLOR} !important; }}
    .alert .count {{ color: {ALERT_COLOR} !important; }}
    .name {{ font-size: 12px; color: #94a3b8; height: 30px; overflow: hidden; font-weight: bold; }}
    .time {{ font-size: 10px; color: #64748b; }}
    a {{ color: #60a5fa; text-decoration: none; font-size: 12px; font-weight: bold; }}
    </style>
""", unsafe_allow_html=True)

# 監視ターゲット
products = [
    {"name": "1枚目: X1 Carbon", "url": "https://www.be-stock.com/shop/un20uas0pj-a003x-set.html"},
    {"name": "2枚目: X1 Carbon", "url": "https://www.be-stock.com/shop/un20uasace-a004x-set.html"},
    {"name": "3枚目: X1 Carbon", "url": "https://www.be-stock.com/shop/un20uasdq7-a004x-set.html"},
    {"name": "4枚目: X13 Gen2 (売切)", "url": "https://www.be-stock.com/shop/un20wls2lw-a002t-set.html"},
    {"name": "5枚目: X13 Gen1", "url": "https://www.be-stock.com/shop/un20t3s5tx-a003t-set.html"},
    {"name": "6枚目: X13 Gen1", "url": "https://www.be-stock.com/shop/un20t3scxg-a002t-set.html"},
    {"name": "7枚目: X13 Gen2 (電池新)", "url": "https://www.be-stock.com/shop/un20wls86x-a001t-set.html"},
    {"name": "8枚目: X13 Gen2 (電池新/4.4万)", "url": "https://www.be-stock.com/shop/un20wls86x-a002t-set.html"},
    {"name": "9枚目: X13 Gen3 (12世代)", "url": "https://www.be-stock.com/shop/un21bqs2cg-a003t-set.html"},
    {"name": "10枚目: X13 Gen2 (512G/B)", "url": "https://www.be-stock.com/shop/un20wls86x-a003t-set.html"},
    {"name": "11枚目: X13 Gen2 (16G/B)", "url": "https://www.be-stock.com/shop/un20wls80v-a003t-set.html"},
    {"name": "12枚目: X13 Gen2 (16G/A/本命)", "url": "https://www.be-stock.com/shop/un20wls80v-a002t-set.html", "super": True},
    {"name": "13枚目: X13 Gen2 (512G/A)", "url": "https://www.be-stock.com/shop/un20wls86x-a004t-set.html"},
    {"name": "14枚目: dynabook G83/HS", "url": "https://www.be-stock.com/shop2/t-a6g9hsfad521-b004-set.html"},
    {"name": "15枚目: LIFEBOOK U9311/F", "url": "https://www.be-stock.com/shop2/f-fmvu34013-b002-set.html"},
    {"name": "16枚目: dynabook G83/HS (16GB 256SSD 多分これ買う)", "url": "https://www.be-stock.com/shop2/t-a6g9hsfad521-b005-set.html"},
    {"name": "Amazon: XPPen Artist 12", "url": "https://www.amazon.co.jp/dp/B09HKTYBV2", "type": "amazon"}
]

def get_data():
    results = []
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    for p in products:
        try:
            res = requests.get(p['url'], headers=headers, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            count = "不明"
            if p.get("type") == "amazon":
                spans = soup.find_all('span', class_='a-color-price')
                for s in spans:
                    txt = s.get_text(strip=True)
                    if "残り" in txt:
                        m = re.search(r'残り\s*(\d+)\s*点', txt)
                        if m: count = m.group(1); break
                if count == "不明" and "在庫あり" in res.text: count = "充足"
            else:
                stock_div = soup.find('div', class_='availability only')
                if stock_div and stock_div.find('strong'):
                    count = stock_div.find('strong').get_text(strip=True)
                elif "在庫切れ" in res.text: count = "0"
            results.append({"p": p, "count": count, "time": datetime.now().strftime("%H:%M")})
        except:
            results.append({"p": p, "count": "ERR", "time": datetime.now().strftime("%H:%M")})
    return results

# タイトル表示
st.title("ThinkPad 在庫監視 Web")
if st.button('今すぐ更新'):
    st.rerun()

# データの表示
data = get_data()
cols = st.columns(4)

for i, item in enumerate(data):
    p = item['p']
    count = item['count']
    unit = "点" if p.get("type") == "amazon" else "台"
    
    # アラート判定
    is_alert = count in ["1", "2", "3"]
    card_class = "card"
    if p.get("super"): card_class += " super"
    if p.get("type") == "amazon": card_class += " amazon"
    if is_alert: card_class += " alert"
    
    with cols[i % 4]:
        st.markdown(f"""
            <div class="{card_class}">
                <div class="name">{p['name']}</div>
                <div class="count">{count}<span style="font-size:15px;">{unit}</span></div>
                <div class="time">確認: {item['time']}</div>
                <a href="{p['url']}" target="_blank">ページを開く →</a>
            </div>
        """, unsafe_allow_html=True)

# 120秒ごとに自動リロードする設定（Webブラウザ側）
time.sleep(120)
st.rerun()
