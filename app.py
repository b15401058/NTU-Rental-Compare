# -*- coding: utf-8 -*-
"""臺大租屋比較網站：直接執行本檔案即可啟動。
首次執行需要網路安裝套件；地址定位與地圖也需要網路。
"""
import sys
import subprocess
import importlib.util
from pathlib import Path

REQUIREMENTS = ['streamlit>=1.40,<2', 'pandas>=2,<3', 'geopy>=2.4,<3', 'folium>=0.17,<1', 'streamlit-folium>=0.23,<1']

def launch():
    import os, socket, time, webbrowser, urllib.request
    modules = ['streamlit', 'pandas', 'geopy', 'folium', 'streamlit_folium']
    missing = [r for m, r in zip(modules, REQUIREMENTS) if importlib.util.find_spec(m) is None]
    if missing:
        print('首次啟動：正在安裝套件，請勿關閉 Thonny。', flush=True)
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', *missing])
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    url = f'http://127.0.0.1:{port}'
    env = os.environ.copy()
    env['NTU_STREAMLIT_CHILD'] = '1'
    env['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
    print('正在啟動網站：' + url, flush=True)
    process = subprocess.Popen([sys.executable, '-m', 'streamlit', 'run', str(Path(__file__).resolve()), '--server.headless=true', '--server.address=127.0.0.1', f'--server.port={port}'], env=env)
    try:
        for _ in range(120):
            if process.poll() is not None:
                raise RuntimeError(f'Streamlit 已結束，錯誤代碼 {process.returncode}；請查看上方訊息。')
            try:
                with urllib.request.urlopen(url + '/_stcore/health', timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError('網站啟動逾時')
        print('網站已啟動！若瀏覽器未開啟，請複製此網址：' + url, flush=True)
        webbrowser.open(url)
        process.wait()
    finally:
        if process.poll() is None:
            process.terminate()

import os
if __name__ == '__main__' and os.environ.get('NTU_STREAMLIT_CHILD') != '1':
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        running_in_streamlit = get_script_run_ctx(suppress_warning=True) is not None
    except Exception:
        running_in_streamlit = False
    if not running_in_streamlit:
        try:
            launch()
        except Exception:
            import traceback
            traceback.print_exc()
            print('啟動失敗，請將上方錯誤訊息截圖。', flush=True)
        raise SystemExit

from io import StringIO

from pathlib import Path
import pandas as pd
from geopy.distance import geodesic
from geopy.geocoders import ArcGIS

STORE_CSV = ['type,name,coordinates\ncs,7-ELEVEN (思源街16號),"25.014375,121.530894"\ncs,7-ELEVEN (新生南路三段94巷3號),"25.017510,121.533041"\ncs,7-ELEVEN (汀州路三段249號),"25.013714,121.534321"\ncs,7-ELEVEN 卓聯門市,"25.014506,121.538161"\ncs,7-ELEVEN 大台門市,"25.017604,121.532554"\ncs,7-ELEVEN 敦親門市,"25.022121,121.540950"\ncs,7-ELEVEN 辛亥門市,"25.023056,121.537115"\ncs,7-ELEVEN 鑫館門市,"25.013020,121.534850"\ncs,全家便利商店 公館店(汀州路三段251號),"25.013642,121.534413"\ncs,全家便利商店 台大二活店,"25.013051,121.536774"\ncs,全家便利商店 台大新女宿店,"25.014727,121.534837"\ncs,全家便利商店 台大新生店,"25.018898,121.533474"\ncs,全家便利商店 台大校內店(羅斯福路四段1號),"25.018046,121.537443"\ncs,全家便利商店 台大楓林店,"25.019416,121.539294"\ncs,全家便利商店 台盛店,"25.018345,121.531404"\ncs,全家便利商店 台科店,"25.012264,121.540728"\ncs,全家便利商店 羅館店,"25.016931,121.530787"\ncs,全家便利商店 辛亥店,"25.021939,121.541212"\ncs,全家便利商店 館中店,"25.015791,121.532632"\ncs,萊爾富 大安台科大店,"25.012983,121.542831"\ncs,萊爾富 大安學霸店,"25.020365,121.544357"\ncs,萊爾富 大安新台大店,"25.017742,121.540297"\ncs,萊爾富 大安溫州店,"25.019046,121.531573"\nsp,家樂福超市 台北羅斯福店,"25.017938,121.531623"\nmt,捷運公館站,"25.014910,121.534220"\nsh,蝦皮店到店 中正公館-智取店,"25.014029,121.533599"\nsh,蝦皮店到店 台大店(羅斯福路三段304號),"25.016225,121.532469"\nsh,蝦皮店到店 大安台大-智取店,"25.021869,121.543199"\nub,YouBike 2.0 公館站2號出口,"25.014616,121.534682"\nub,YouBike 2.0 公館站3號出口,"25.015510,121.533740"\nub,YouBike 2.0 台科大側門,"25.012950,121.539730"\nub,YouBike 2.0 台科大側門2,"25.013370,121.539090"\nub,YouBike 2.0 大學里(新生南路三段),"25.017440,121.533340"\nub,YouBike 2.0 大學里(辛亥路側),"25.021120,121.534070"\nub,YouBike 2.0 學府里(校內),"25.016990,121.535740"\nub,YouBike 2.0 學府里(校內2),"25.015950,121.537910"\nub,YouBike 2.0 學府里(校內3),"25.017040,121.538880"\nub,YouBike 2.0 學府里(校內4),"25.013550,121.536730"\nub,YouBike 2.0 學府里(總圖書館旁),"25.016900,121.540310"\nub,YouBike 2.0 水源里(公館站旁),"25.014910,121.534380"\nub,YouBike 2.0 水源里(公館站旁2),"25.015069,121.533828"\nub,YouBike 2.0 男一舍前,"25.016370,121.545350"\nub,YouBike 2.0 龍坡里(新生南路側),"25.022180,121.534740"\nub,YouBike 2.0 龍坡里(新生南路側2),"25.022670,121.534100"\nub,YouBike 2.0 龍淵里(辛亥路側),"25.021010,121.541530"\nub,YouBike 2.0 龍門里(辛亥路側),"25.022200,121.536260"\n', 'type,name,coordinates\ncs,7-ELEVEN (和平東路三段1巷51號),"25.026613,121.546896"\ncs,7-ELEVEN (思源街16號),"25.014375,121.530894"\ncs,7-ELEVEN (新生南路三段94巷3號),"25.017510,121.533041"\ncs,7-ELEVEN (汀州路三段249號),"25.013714,121.534321"\ncs,7-ELEVEN 卓聯門市,"25.014506,121.538161"\ncs,7-ELEVEN 古亭門市,"25.022411,121.523688"\ncs,7-ELEVEN 台師大門市,"25.008113,121.536607"\ncs,7-ELEVEN 合旺門市,"25.028505,121.545410"\ncs,7-ELEVEN 和安門市,"25.022178,121.554646"\ncs,7-ELEVEN 和樂門市,"25.020621,121.553318"\ncs,7-ELEVEN 大台門市,"25.017604,121.532554"\ncs,7-ELEVEN 師大門市,"25.023221,121.528580"\ncs,7-ELEVEN 技安門市,"25.024621,121.550831"\ncs,7-ELEVEN 敦親門市,"25.022121,121.540950"\ncs,7-ELEVEN 新羅福門市,"25.021949,121.526357"\ncs,7-ELEVEN 樂安門市,"25.021947,121.550934"\ncs,7-ELEVEN 溫州門市,"25.019333,121.529964"\ncs,7-ELEVEN 科技站門市,"25.026264,121.543649"\ncs,7-ELEVEN 科興門市,"25.025634,121.543880"\ncs,7-ELEVEN 至善門市,"25.022331,121.543530"\ncs,7-ELEVEN 辛亥門市,"25.023056,121.537115"\ncs,7-ELEVEN 鑫館門市,"25.013020,121.534850"\ncs,7-ELEVEN 龍延門市,"25.023983,121.529336"\ncs,7-ELEVEN 龍泉門市,"25.021065,121.528138"\ncs,全家便利商店 (汀州路四段77號),"25.008030,121.537595"\ncs,全家便利商店 (辛亥路一段13號),"25.019051,121.527944"\ncs,全家便利商店 公館店(汀州路三段251號),"25.013642,121.534413"\ncs,全家便利商店 古亭店,"25.024680,121.524543"\ncs,全家便利商店 台大二活店,"25.013051,121.536774"\ncs,全家便利商店 台大新女宿店,"25.014727,121.534837"\ncs,全家便利商店 台大新生店,"25.018898,121.533474"\ncs,全家便利商店 台大校內店(羅斯福路四段1號),"25.018046,121.537443"\ncs,全家便利商店 台大楓林店,"25.019416,121.539294"\ncs,全家便利商店 台盛店,"25.018345,121.531404"\ncs,全家便利商店 台科店,"25.012264,121.540728"\ncs,全家便利商店 和富店,"25.025023,121.543955"\ncs,全家便利商店 和東店,"25.024920,121.541760"\ncs,全家便利商店 和欣店(復興南路二段362號),"25.021825,121.543188"\ncs,全家便利商店 崇德店,"25.024385,121.553756"\ncs,全家便利商店 師大店,"25.023397,121.528561"\ncs,全家便利商店 樂和店,"25.028176,121.550091"\ncs,全家便利商店 羅館店,"25.016931,121.530787"\ncs,全家便利商店 興和店,"25.028265,121.543784"\ncs,全家便利商店 辛亥店,"25.021939,121.541212"\ncs,全家便利商店 館中店,"25.015791,121.532632"\ncs,萊爾富 台北安興店,"25.028239,121.543200"\ncs,萊爾富 大安台科大店,"25.012983,121.542831"\ncs,萊爾富 大安學霸店,"25.020365,121.544357"\ncs,萊爾富 大安新台大店,"25.017742,121.540297"\ncs,萊爾富 大安溫州店,"25.019046,121.531573"\ncs,萊爾富 文山師大店,"25.008291,121.534844"\nsp,全聯福利中心 大安北教大店,"25.025434,121.545272"\nsp,全聯福利中心 大安店,"25.025892,121.543725"\nsp,全聯福利中心 大安方和店,"25.021660,121.551200"\nsp,全聯福利中心 大安泰順店,"25.022707,121.531302"\nsp,全聯福利中心 文山興隆店,"25.004456,121.540381"\nsp,全聯福利中心 文山萬年店,"25.004432,121.536329"\nsp,家樂福超市 台北四維店(Google名稱:樂家康超市),"25.027182,121.545760"\nsp,家樂福超市 台北新生南店,"25.025746,121.534531"\nsp,家樂福超市 台北羅斯福店(Google名稱:樂家康超市),"25.017938,121.531623"\nsp,家樂福超市 大安和平東店(Google名稱:樂家康超市),"25.026696,121.530743"\nmt,捷運公館站,"25.014910,121.534220"\nmt,捷運台電大樓站,"25.020497,121.528300"\nmt,捷運科技大樓站,"25.026079,121.543461"\nsh,蝦皮店到店 中正公館-智取店,"25.014029,121.533599"\nsh,蝦皮店到店 台大店(羅斯福路三段304號),"25.016225,121.532469"\nsh,蝦皮店到店 大安台大-智取店,"25.021869,121.543199"\nsh,蝦皮店到店 大安師大-智取店,"25.021949,121.527142"\nsh,蝦皮店到店 大安新生南智取店,"25.020004,121.533569"\nsh,蝦皮店到店 大安溫州店,"25.025745,121.533430"\nsh,蝦皮店到店 大安科技-智取店,"25.025341,121.541395"\nsh,蝦皮店到店 大安臥龍-智取店,"25.020168,121.552542"\nsh,蝦皮店到店 大安龍陣-智取店,"25.026939,121.540667"\nsh,蝦皮店到店 文山萬福智取店,"25.004675,121.538435"\nub,YouBike 2.0 公館站2號出口,"25.014616,121.534682"\nub,YouBike 2.0 公館站3號出口,"25.015510,121.533740"\nub,YouBike 2.0 古風里(辛亥路側),"25.021930,121.531650"\nub,YouBike 2.0 古風里(辛亥路側2),"25.021280,121.530340"\nub,YouBike 2.0 台科大側門,"25.012950,121.539730"\nub,YouBike 2.0 台科大側門2,"25.013370,121.539090"\nub,YouBike 2.0 大學里(新生南路三段),"25.017440,121.533340"\nub,YouBike 2.0 大學里(辛亥路一段),"25.020210,121.529420"\nub,YouBike 2.0 大學里(辛亥路一段2),"25.019860,121.529820"\nub,YouBike 2.0 大學里(辛亥路側),"25.021120,121.534070"\nub,YouBike 2.0 學府里(校內),"25.016990,121.535740"\nub,YouBike 2.0 學府里(校內2),"25.015950,121.537910"\nub,YouBike 2.0 學府里(校內3),"25.017040,121.538880"\nub,YouBike 2.0 學府里(校內4),"25.013550,121.536730"\nub,YouBike 2.0 學府里(總圖書館旁),"25.016900,121.540310"\nub,YouBike 2.0 林興里(台電大樓站5號出口),"25.020750,121.527710"\nub,YouBike 2.0 林興里(河濱公園旁),"25.016020,121.525650"\nub,YouBike 2.0 水源里(公館站旁),"25.014910,121.534380"\nub,YouBike 2.0 水源里(公館站旁2),"25.015069,121.533828"\nub,YouBike 2.0 水源里(水源路側),"25.013741,121.530680"\nub,YouBike 2.0 男一舍前,"25.016370,121.545350"\nub,YouBike 2.0 福水里(水岸旁),"25.014697,121.531908"\nub,YouBike 2.0 福水里(水源路側2),"25.015250,121.530090"\nub,YouBike 2.0 立品里(和平東路三段),"25.021860,121.555320"\nub,YouBike 2.0 群賢里(科技大樓站旁),"25.025650,121.543570"\nub,YouBike 2.0 臥龍里(北教大旁),"25.024720,121.544170"\nub,YouBike 2.0 萬年里(台師大旁),"25.007920,121.537310"\nub,YouBike 2.0 萬年里(台師大旁2),"25.007530,121.537190"\nub,YouBike 2.0 頂東里(台電大樓站旁),"25.021020,121.527510"\nub,YouBike 2.0 龍坡里(新生南路側),"25.022180,121.534740"\nub,YouBike 2.0 龍坡里(新生南路側2),"25.022670,121.534100"\nub,YouBike 2.0 龍淵里(和平東路二段),"25.022630,121.539060"\nub,YouBike 2.0 龍淵里(社科院對面),"25.021530,121.542990"\nub,YouBike 2.0 龍淵里(辛亥路側),"25.021010,121.541530"\nub,YouBike 2.0 龍淵里(通化街118巷口),"25.024290,121.543280"\nub,YouBike 2.0 龍生里(和平東路二段),"25.025550,121.539510"\nub,YouBike 2.0 龍生里(科技大樓站2號出口),"25.025920,121.543280"\nub,YouBike 2.0 龍生里(科技大樓站旁2),"25.026050,121.543600"\nub,YouBike 2.0 龍門里(辛亥路側),"25.022200,121.536260"\nub,YouBike 2.0 龍門里(龍門國中後方),"25.024680,121.539650"\n']
TYPES={'cs':'四大超商','sp':'超市','sh':'蝦皮店到店','mt':'捷運站','ub':'YouBike 站'}

def load_stores():
    d=pd.concat([pd.read_csv(StringIO(csv)) for csv in STORE_CSV],ignore_index=True)
    d[['lat','lon']]=d.coordinates.str.split(',',expand=True).astype(float)
    return d.drop_duplicates(['type','name','lat','lon']).reset_index(drop=True)

def locate(address):
    result=ArcGIS(timeout=10).geocode('台灣 '+address)
    if not result: raise ValueError('找不到地址，請補充門牌')
    return result.latitude,result.longitude,result.address


def analyze(homes,prefs,stores, radius=500):
    rows=[]; details=[]
    for h in homes:
        origin=(h['lat'],h['lon']); d=stores.copy()
        d['distance_m']=[geodesic(origin,(a,b)).meters for a,b in zip(d.lat,d.lon)]
        near=d[d.distance_m<=radius]
        r={'房源':h['name'],'地址':h['address'],'月租金':h['rent'],'坪數':h['area'],'樓層':h['floor'],'符合預算':'✓' if h['rent']<=prefs['budget']['rent_budget_max'] else '✗'}
        for k,label in TYPES.items():
            subset=d[d.type==k]; r[label+'最近距離(m)']=round(subset.distance_m.min()) if len(subset) else None
            r[label+'數量']=int((near.type==k).sum())
        r['偏好設施數量']=sum(r.get(x+'數量',0) for x in prefs['living_preferences']['desired_amenities'])
        checks=[]
        for key,label in [('mrt','捷運站'),('youbike','YouBike 站'),('bus','公車站')]:
            limit=prefs['transit_proximity'].get(key+'_max_distance_m')
            if limit is not None:
                val=r.get(label+'最近距離(m)'); checks.append('未知' if val is None else ('符合' if val<=limit else '不符'))
        if checks:
            r['交通站點需求']='✗' if '不符' in checks else ('未知' if '未知' in checks else '✓')
        rows.append(r)
    df=pd.DataFrame(rows)
    return df,pd.DataFrame(details)

# """
# 租屋真實成本比較平台 - B 模組：使用者偏好與日常動線設定介面（MVP）
# 
# 對外介面：
#     render_preference_settings() -> dict
#         繪製介面，並將彙整結果即時寫入 st.session_state["user_preferences"]，
#         同時回傳該字典。
# 
# 單獨測試：
#     streamlit run module_b_preferences.py
# """

import streamlit as st

# ---------------------------------------------------------------------------
# 常數設定
# ---------------------------------------------------------------------------
NTU_BUILDINGS = {
    "博雅教學館": (25.0185, 121.5367),
    "普通教學館": (25.0191, 121.5373),
    "新生教學館": (25.0196, 121.5385),
    "共同教學館": (25.0155, 121.5376),
    "綜合教學館": (25.0180, 121.5393),
    "管理學院一號館": (25.0135, 121.5375),
    "社會科學院（頤賢館）": (25.0209, 121.5422),
    "法律學院（霖澤館）": (25.0204, 121.5435),
    "電機資訊學院（博理館）": (25.0193, 121.5425),
    "工學院綜合大樓": (25.0182, 121.5412),
    "文學院": (25.0168, 121.5359),
    "理學院（思亮館）": (25.0174, 121.5396),
}

TRANSPORT_MODES = ["步行", "公車", "YouBike", "捷運"]
AMENITY_OPTIONS = ["四大超商", "超市", "蝦皮店到店"]
NTU_ADDRESS_PREFIX = "國立臺灣大學"

# 評分權重項目：key 會成為輸出欄位名稱
WEIGHT_CONFIG = {
    "total_cost": "每月實際支出（房租＋通勤費用）",
    "commute_time": "通勤時數",
    "amenities": "生活機能",
}
WEIGHT_LABELS = {1: "不太在意", 2: "稍微在意", 3: "普通", 4: "蠻重視", 5: "非常重視"}

# 交通站點距離需求：key 會成為輸出欄位前綴（例如 mrt_max_distance_m）
PROXIMITY_CONFIG = {
    "mrt": {"label": "捷運站", "default_m": 500, "default_enabled": False},
    "bus": {"label": "公車站", "default_m": 300, "default_enabled": False},
    "youbike": {"label": "YouBike 站", "default_m": 300, "default_enabled": False},
}

# session_state 內部使用的 key
_CUSTOM_LIST_KEY = "custom_locations"  # 自訂地點的 id 清單
_CUSTOM_COUNTER_KEY = "custom_location_counter"  # 遞增 id 計數器
_OUTPUT_KEY = "user_preferences"


# ---------------------------------------------------------------------------
# 自訂地點的 session_state 管理
# ---------------------------------------------------------------------------
def _init_state() -> None:
    if _CUSTOM_LIST_KEY not in st.session_state:
        st.session_state[_CUSTOM_LIST_KEY] = []
    if _CUSTOM_COUNTER_KEY not in st.session_state:
        st.session_state[_CUSTOM_COUNTER_KEY] = 0


def _add_custom_location() -> None:
    """新增一筆空白自訂地點（以遞增 id 作為 widget key，避免刪除後錯位）。"""
    new_id = st.session_state[_CUSTOM_COUNTER_KEY]
    st.session_state[_CUSTOM_COUNTER_KEY] += 1
    st.session_state[_CUSTOM_LIST_KEY].append(new_id)


def _delete_custom_location(loc_id: int) -> None:
    """刪除指定 id 的自訂地點，並清掉對應的 widget 狀態。"""
    if loc_id in st.session_state[_CUSTOM_LIST_KEY]:
        st.session_state[_CUSTOM_LIST_KEY].remove(loc_id)
    for field in ("name", "addr", "trips", "mode"):
        st.session_state.pop(f"custom_{field}_{loc_id}", None)


# ---------------------------------------------------------------------------
# 各區塊繪製函式
# ---------------------------------------------------------------------------
def _render_budget_section() -> dict:
    st.subheader("① 預算設定")

    rent_budget_max = st.number_input(
        "期望每月帳面租金上限（元）",
        min_value=3000,
        max_value=50000,
        value=10000,
        step=500,
        key="rent_budget_max",
    )
    return {"rent_budget_max": int(rent_budget_max)}


def _render_ntu_destinations() -> list:
    st.markdown("#### Part A：台大校內常去系館")

    selected = st.multiselect(
        "選擇你常去的校內系館（可複選）",
        options=list(NTU_BUILDINGS.keys()),
        default=["博雅教學館"],
        key="ntu_selected_buildings",
    )

    destinations = []
    for name in selected:
        lat, lon = NTU_BUILDINGS[name]
        col_name, col_trips, col_mode = st.columns([2, 2, 2])
        with col_name:
            st.markdown(f"**{name}**")
        with col_trips:
            trips = st.number_input(
                "每週往返次數（來回算 1 次）",
                min_value=1,
                max_value=14,
                value=5,
                step=1,
                key=f"ntu_trips_{name}",
            )
        with col_mode:
            mode = st.selectbox(
                "主要交通方式",
                options=TRANSPORT_MODES,
                index=TRANSPORT_MODES.index("步行"),
                key=f"ntu_mode_{name}",
            )

        destinations.append(
            {
                "name": name,
                "category": "ntu_preset",
                "address": f"{NTU_ADDRESS_PREFIX}{name}",
                "lat": lat,
                "lon": lon,
                "weekly_round_trips": int(trips),
                "transport_mode": mode,
            }
        )
    return destinations


def _render_custom_destinations() -> list:
    st.markdown("#### Part B：其他自訂常去地點（打工、家教、實習等）")

    st.button("➕ 新增自訂地點", on_click=_add_custom_location, key="btn_add_custom")

    destinations = []
    incomplete_found = False

    for idx, loc_id in enumerate(list(st.session_state[_CUSTOM_LIST_KEY]), start=1):
        with st.container(border=True):
            st.markdown(f"**自訂地點 {idx}**")
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input(
                    "地點名稱",
                    placeholder="例如：大安區家教",
                    key=f"custom_name_{loc_id}",
                ).strip()
            with col2:
                address = st.text_input(
                    "完整地址",
                    placeholder="請輸入完整路名與門牌，例如：台北市大安區復興南路二段 100 號",
                    key=f"custom_addr_{loc_id}",
                    help="地址越完整，後續地圖定位與路線計算越準確",
                ).strip()

            col3, col4, col5 = st.columns([2, 2, 1])
            with col3:
                trips = st.number_input(
                    "每週往返次數（來回算 1 次）",
                    min_value=1,
                    max_value=14,
                    value=2,
                    step=1,
                    key=f"custom_trips_{loc_id}",
                )
            with col4:
                mode = st.selectbox(
                    "主要交通方式",
                    options=TRANSPORT_MODES,
                    index=TRANSPORT_MODES.index("捷運"),
                    key=f"custom_mode_{loc_id}",
                )
            with col5:
                st.write("")  # 對齊按鈕高度
                st.button(
                    "🗑️ 刪除此地點",
                    on_click=_delete_custom_location,
                    args=(loc_id,),
                    key=f"custom_del_{loc_id}",
                )

            if name and not address:
                incomplete_found = True
                st.info("💡 已填寫地點名稱，請再補上完整地址，系統才能計算此地點的通勤成本。")

            # 地址是 C 組定位的必要資訊：沒有地址就不輸出
            if address:
                destinations.append(
                    {
                        "name": name or f"自訂地點{idx}",
                        "category": "custom",
                        "address": address,
                        "lat": None,
                        "lon": None,
                        "weekly_round_trips": int(trips),
                        "transport_mode": mode,
                    }
                )

    if incomplete_found:
        st.caption("※ 尚未填寫地址的地點不會納入通勤計算。")

    return destinations


def _render_destination_section() -> list:
    st.subheader("② 常去地點與通勤頻率設定")
    ntu_dests = _render_ntu_destinations()
    st.divider()
    custom_dests = _render_custom_destinations()
    return ntu_dests + custom_dests


def _render_proximity_section() -> dict:
    st.subheader("③ 周邊交通站點距離需求")
    st.caption("勾選後可設定房源與最近站點的最大距離；未勾選代表不限制。")

    proximity = {}
    for key, cfg in PROXIMITY_CONFIG.items():
        col_check, col_dist = st.columns([2, 3])
        with col_check:
            enabled = st.checkbox(
                f"希望距離最近{cfg['label']}一定距離內",
                value=cfg["default_enabled"],
                key=f"prox_enabled_{key}",
            )
        with col_dist:
            distance = st.number_input(
                f"{cfg['label']}最大距離（公尺）",
                min_value=100,
                max_value=2000,
                value=cfg["default_m"],
                step=50,
                key=f"prox_dist_{key}",
                disabled=not enabled,
            )
        proximity[f"{key}_max_distance_m"] = int(distance) if enabled else None

    return proximity


def _render_living_section() -> dict:
    st.subheader("④ 周邊生活機能需求")

    desired_amenities = st.multiselect(
        "期望周邊具備的生活機能",
        options=AMENITY_OPTIONS,
        default=["四大超商", "超市"],
        key="desired_amenities",
    )
    return {
        "desired_amenities": list(desired_amenities),
    }


def render_preference_settings() -> dict:
    """繪製 B 模組介面，並將彙整結果存入 st.session_state["user_preferences"]。

    Returns:
        dict: 符合 Data Contract 的使用者偏好字典。
    """
    _init_state()

    budget = _render_budget_section()
    st.divider()
    destinations = _render_destination_section()
    st.divider()
    proximity = _render_proximity_section()
    st.divider()
    living = _render_living_section()

    preferences = {
        "budget": budget,
        "destinations": destinations,
        "transit_proximity": proximity,
        "living_preferences": living,
    }
    st.session_state[_OUTPUT_KEY] = preferences

    if not destinations:
        st.info("目前尚未設定任何常去地點。")

    return preferences


# ---------------------------------------------------------------------------
# 單獨測試入口
# ---------------------------------------------------------------------------

import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title='NTU Rental Compare',page_icon='🏠',layout='wide')
st.title('NTU Rental Compare｜臺大租屋比較')
@st.cache_data
def stores_data(): return load_stores()
@st.cache_data(ttl=86400)
def geocode(address): return locate(address)
stores=stores_data()
if 'homes' not in st.session_state: st.session_state.homes=[]
if 'result' not in st.session_state: st.session_state.result=None
pages=['① 候選房源','② 個人偏好','③ 比較結果']
if 'page' not in st.session_state: st.session_state.page=pages[0]
def next_home_name():
    used={h['name'] for h in st.session_state.homes}
    start=st.session_state.get('home_name_counter',0)
    while chr(65+start) in used and start<25:
        start+=1
    return chr(65+start) if start<26 else f'房源 {start+1}'

def go(page):
    st.session_state.page=page
# Preserve preference widget values when their page is hidden.
for key in st.session_state.get('preference_widget_keys', []):
    if key in st.session_state and not key.startswith('custom_del_'):
        st.session_state[key]=st.session_state[key]
st.radio('操作步驟',pages,key='page',horizontal=True)
if st.session_state.page==pages[0]:
    st.subheader('新增房源')
    for key,default in [('name',next_home_name()),('address',''),('rent',0),('area',0.),('floor','')]:
        if 'home_'+key not in st.session_state: st.session_state['home_'+key]=default
    name=st.text_input('房源名稱（必填）',key='home_name')
    address=st.text_input('完整地址',key='home_address')
    a,b,c=st.columns(3)
    rent=a.number_input('月租金',min_value=0,step=500,key='home_rent')
    area=b.number_input('坪數（未知填0）',min_value=0.,key='home_area')
    floor=c.text_input('樓層',key='home_floor')
    def add_home():
        try:
            if not name.strip(): raise ValueError('請填寫房源名稱')
            if not address.strip() or rent<=0: raise ValueError('請確認地址及租金')
            if len(st.session_state.homes)>=5: raise ValueError('最多五間房源')
            lat,lon,matched=geocode(address)
            if not (24.9<lat<25.15 and 121.4<lon<121.65): raise ValueError('不在臺北試點附近')
            label=name.strip()
            if any(h['name']==label for h in st.session_state.homes): raise ValueError('房源名稱不可重複')
            st.session_state.homes.append(dict(name=label,address=address,rent=rent,area=area,floor=floor,lat=lat,lon=lon))
            st.session_state.result=None
            st.session_state.home_name_counter=st.session_state.get('home_name_counter',0)+1
            for k,v in [('name',next_home_name()),('address',''),('rent',0),('area',0.),('floor','')]: st.session_state['home_'+k]=v
            st.session_state.home_notice=('success','已新增：'+label+'；定位：'+matched)
        except Exception as e: st.session_state.home_notice=('error',str(e))
    st.button('新增房源',type='primary',on_click=add_home)
    if 'home_notice' in st.session_state:
        kind,msg=st.session_state.pop('home_notice'); getattr(st,kind)(msg)
    for i,h in enumerate(st.session_state.homes):
        a,b=st.columns([5,1]); a.write(f"**{h['name']}** ｜ {h['address']} ｜ NT$ {h['rent']:,} ｜ {h['lat']:.5f}, {h['lon']:.5f}")
        if b.button('刪除',key=f'del{i}'): st.session_state.homes.pop(i); st.session_state.result=None; st.rerun()
    st.button('下一步：個人偏好',on_click=go,args=(pages[1],),disabled=len(st.session_state.homes)<2)
elif st.session_state.page==pages[1]:
    before=set(st.session_state.keys())
    prefs=render_preference_settings()
    radius=st.slider('生活機能搜尋半徑（直線公尺）',100,1000,500,100,key='radius')
    st.session_state.preference_widget_keys=[k for k in st.session_state if not k.startswith('custom_del_') and (k.startswith(('ntu_','custom_','prox_','loc_')) or k in ('rent_budget_max','desired_amenities','radius'))]
    st.button('下一步：比較結果',on_click=go,args=(pages[2],))
else:
    prefs=st.session_state.get(_OUTPUT_KEY)
    radius=st.session_state.get('radius',500)
    compare_col, progress_col = st.columns([1, 3], vertical_alignment='center')
    progress = progress_col.empty()
    if compare_col.button('開始比較／更新結果',type='primary'):
        try:
            with progress.container(), st.spinner('正在比較房源，請稍候…', show_time=True):
                if len(st.session_state.homes)<2: raise ValueError('請至少新增兩間房源')
                if prefs is None: raise ValueError('請先完成個人偏好設定')
                dests=[dict(d) for d in prefs['destinations']]
                for d in dests:
                    if d['lat'] is None: d['lat'],d['lon'],_=geocode(d['address'])
                df,detail=analyze(st.session_state.homes,prefs,stores,radius)
                st.session_state.result=(df,detail,dests,radius)
        except Exception as e: st.session_state.result=None; st.error(str(e))
        finally: progress.empty()
    if st.session_state.result is not None:
        df,detail,dests,r=st.session_state.result
        st.dataframe(df,width="stretch",hide_index=True)
        m=folium.Map(location=[25.018,121.539],zoom_start=15)
        for h in st.session_state.homes:
            folium.Marker([h['lat'],h['lon']],tooltip=h['name'],icon=folium.Icon(color='blue',icon='home')).add_to(m)
            folium.Circle([h['lat'],h['lon']],radius=r,fill=False,color='blue').add_to(m)
        for d in dests: folium.Marker([d['lat'],d['lon']],tooltip=d['name'],icon=folium.Icon(color='red')).add_to(m)
        for k,label in TYPES.items():
            group=folium.FeatureGroup(name=label,show=k in ('cs','sp'))
            for row in stores[stores.type==k].itertuples(): folium.CircleMarker([row.lat,row.lon],radius=4,tooltip=row.name,color='green',fill=True).add_to(group)
            group.add_to(m)
        folium.LayerControl().add_to(m); st_folium(m,height=500,width=900,returned_objects=[])
    st.button('返回候選房源',on_click=go,args=(pages[0],))
