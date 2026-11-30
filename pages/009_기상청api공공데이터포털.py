
import streamlit as st
import requests
import datetime
import math
from urllib.parse import unquote
from zoneinfo import ZoneInfo

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="오늘의 날씨",
    page_icon="🐰",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")

API_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)

# ==========================================
# 2. 지역 목록
# ==========================================

REGIONS = {
    "서울특별시": [
        "종로구", "중구", "용산구", "성동구", "광진구",
        "동대문구", "중랑구", "성북구", "강북구", "도봉구",
        "노원구", "은평구", "서대문구", "마포구", "양천구",
        "강서구", "구로구", "금천구", "영등포구", "동작구",
        "관악구", "서초구", "강남구", "송파구", "강동구"
    ],
    "부산광역시": [
        "중구", "서구", "동구", "영도구", "부산진구",
        "동래구", "남구", "북구", "해운대구", "사하구",
        "금정구", "강서구", "연제구", "수영구", "사상구",
        "기장군"
    ],
    "대구광역시": [
        "중구", "동구", "서구", "남구", "북구",
        "수성구", "달서구", "달성군", "군위군"
    ],
    "인천광역시": [
        "중구", "동구", "미추홀구", "연수구", "남동구",
        "부평구", "계양구", "서구", "강화군", "옹진군"
    ],
    "광주광역시": [
        "동구", "서구", "남구", "북구", "광산구"
    ],
    "대전광역시": [
        "동구", "중구", "서구", "유성구", "대덕구"
    ],
    "울산광역시": [
        "중구", "남구", "동구", "북구", "울주군"
    ],
    "세종특별자치시": [
        "세종시"
    ],
    "경기도": [
        "수원시", "용인시", "고양시", "성남시", "화성시",
        "부천시", "남양주시", "안산시", "안양시", "평택시",
        "시흥시", "파주시", "김포시", "의정부시", "광주시",
        "하남시", "광명시", "군포시", "오산시", "이천시",
        "안성시", "구리시", "의왕시", "포천시", "양주시",
        "동두천시", "과천시", "여주시", "양평군", "가평군",
        "연천군"
    ],
    "강원특별자치도": [
        "춘천시", "원주시", "강릉시", "동해시", "태백시",
        "속초시", "삼척시", "홍천군", "횡성군", "영월군",
        "평창군", "정선군", "철원군", "화천군", "양구군",
        "인제군", "고성군", "양양군"
    ],
    "충청북도": [
        "청주시", "충주시", "제천시", "보은군", "옥천군",
        "영동군", "증평군", "진천군", "괴산군", "음성군",
        "단양군"
    ],
    "충청남도": [
        "천안시", "공주시", "보령시", "아산시", "서산시",
        "논산시", "계룡시", "당진시", "금산군", "부여군",
        "서천군", "청양군", "홍성군", "예산군", "태안군"
    ],
    "전북특별자치도": [
        "전주시", "군산시", "익산시", "정읍시", "남원시",
        "김제시", "완주군", "진안군", "무주군", "장수군",
        "임실군", "순창군", "고창군", "부안군"
    ],
    "전라남도": [
        "목포시", "여수시", "순천시", "나주시", "광양시",
        "담양군", "곡성군", "구례군", "고흥군", "보성군",
        "화순군", "장흥군", "강진군", "해남군", "영암군",
        "무안군", "함평군", "영광군", "장성군", "완도군",
        "진도군", "신안군"
    ],
    "경상북도": [
        "포항시", "경주시", "김천시", "안동시", "구미시",
        "영주시", "영천시", "상주시", "문경시", "경산시",
        "의성군", "청송군", "영양군", "영덕군", "청도군",
        "고령군", "성주군", "칠곡군", "예천군", "봉화군",
        "울진군", "울릉군"
    ],
    "경상남도": [
        "창원시", "진주시", "통영시", "사천시", "김해시",
        "밀양시", "거제시", "양산시", "의령군", "함안군",
        "창녕군", "고성군", "남해군", "하동군", "산청군",
        "함양군", "거창군", "합천군"
    ],
    "제주특별자치도": [
        "제주시", "서귀포시"
    ]
}

# ==========================================
# 3. 화면 디자인
# ==========================================

def set_weather_style(kind):

    backgrounds = {
        "sun": "linear-gradient(135deg,#BDEBFF,#FFF4CF)",
        "hot": "linear-gradient(135deg,#FFD6A5,#FFE5D5)",
        "cold": "linear-gradient(135deg,#D6ECFF,#E7E3FF)",
        "rain": "linear-gradient(135deg,#B8CADF,#E0E9F3)",
        "snow": "linear-gradient(135deg,#E2F2FF,#F1EDFF)",
        "cloud": "linear-gradient(135deg,#DCE5EC,#F5F6F8)"
    }

    bg = backgrounds.get(kind, backgrounds["sun"])

    st.markdown(f"""
    <style>
    .stApp {{
        background: {bg};
        background-attachment: fixed;
    }}

    .main .block-container {{
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}

    .weather-card {{
        background: rgba(255,255,255,0.78);
        border-radius: 22px;
        padding: 20px 12px;
        text-align: center;
        box-shadow: 0 5px 18px rgba(80,100,130,0.08);
        min-height: 205px;
        margin-bottom: 12px;
    }}

    .rabbit {{
        font-size: 90px;
        text-align: center;
        margin: 10px;
    }}

    .rabbit-message {{
        background: rgba(255,255,255,0.88);
        padding: 20px;
        border-radius: 22px;
        text-align: center;
        color: #52677B;
        font-size: 18px;
        margin: 15px 0 25px 0;
    }}

    .temperature {{
        font-size: 72px;
        font-weight: 800;
        color: #405D78;
        text-align: center;
    }}

    .sub-text {{
        text-align: center;
        color: #70879B;
        font-size: 16px;
    }}

    .weather-title {{
        text-align: center;
        color: #526F8C;
        font-size: 38px;
        font-weight: 800;
    }}

    div[data-testid="stSelectbox"] {{
        background: rgba(255,255,255,0.55);
        border-radius: 12px;
    }}

    </style>
    """, unsafe_allow_html=True)


# ==========================================
# 4. 지역 좌표 검색
# ==========================================

@st.cache_data(ttl=86400)
def get_location(province, district):

    query = f"{district}, {province}, South Korea"

    url = "https://nominatim.openstreetmap.org/search"

    headers = {
        "User-Agent": "TodayWeatherStreamlitApp/1.0"
    }

    response = requests.get(
        url,
        params={
            "q": query,
            "format": "json",
            "limit": 1,
            "countrycodes": "kr"
        },
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result:
        raise ValueError("선택한 지역의 좌표를 찾을 수 없습니다.")

    lat = float(result[0]["lat"])
    lon = float(result[0]["lon"])

    return lat, lon


# ==========================================
# 5. 위도, 경도를 기상청 격자로 변환
# ==========================================

def convert_grid(lat, lon):

    RE = 6371.00877
    GRID = 5.0
    SLAT1 = 30.0
    SLAT2 = 60.0
    OLON = 126.0
    OLAT = 38.0
    XO = 43
    YO = 136

    DEGRAD = math.pi / 180.0

    re = RE / GRID
    slat1 = SLAT1 * DEGRAD
    slat2 = SLAT2 * DEGRAD
    olon = OLON * DEGRAD
    olat = OLAT * DEGRAD

    sn = math.log(
        math.cos(slat1) / math.cos(slat2)
    ) / math.log(
        math.tan(math.pi / 4 + slat2 / 2) /
        math.tan(math.pi / 4 + slat1 / 2)
    )

    sf = (
        math.tan(math.pi / 4 + slat1 / 2) ** sn
        * math.cos(slat1) / sn
    )

    ro = (
        re * sf /
        math.tan(math.pi / 4 + olat / 2) ** sn
    )

    ra = (
        re * sf /
        math.tan(math.pi / 4 + lat * DEGRAD / 2) ** sn
    )

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2 * math.pi

    if theta < -math.pi:
        theta += 2 * math.pi

    theta *= sn

    nx = int(ra * math.sin(theta) + XO + 0.5)
    ny = int(ro - ra * math.cos(theta) + YO + 0.5)

    return nx, ny


# ==========================================
# 6. 기상청 API 연결
# ==========================================

def call_kma(endpoint, params):

    if "kma_api" not in st.secrets:
        raise ValueError(
            "Streamlit Secrets에 kma_api가 등록되어 있지 않습니다."
        )

    api_key = unquote(str(st.secrets["kma_api"]).strip())

    request_params = params.copy()

    request_params.update({
        "serviceKey": api_key,
        "dataType": "JSON",
        "pageNo": 1,
        "numOfRows": 1000
    })

    response = requests.get(
        f"{API_URL}/{endpoint}",
        params=request_params,
        timeout=25
    )

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError:
        raise ValueError(
            "API 응답을 JSON으로 읽을 수 없습니다. 인증키와 API 응답을 확인해 주세요."
        )

    response_data = data.get("response", {})
    header = response_data.get("header", {})

    if header.get("resultCode") != "00":
        raise ValueError(
            header.get("resultMsg", "기상청 API 오류")
        )

    items = response_data.get("body", {}).get(
        "items", {}
    ).get("item", [])

    return items


# ==========================================
# 7. 현재 기온 조회
# ==========================================

def get_current_temperature(nx, ny):

    now = datetime.datetime.now(KST)

    available = now - datetime.timedelta(minutes=10)

    base_date = available.strftime("%Y%m%d")
    base_time = available.strftime("%H00")

    items = call_kma(
        "getUltraSrtNcst",
        {
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    for item in items:

        if item["category"] == "T1H":
            return float(item["obsrValue"])

    raise ValueError("현재 기온 자료가 없습니다.")


# ==========================================
# 8. 단기예보 발표 시각 계산
# ==========================================

def get_base_time(now):

    times = [2, 5, 8, 11, 14, 17, 20, 23]

    available = now - datetime.timedelta(minutes=10)

    for hour in reversed(times):

        candidate = available.replace(
            hour=hour,
            minute=0,
            second=0,
            microsecond=0
        )

        if candidate <= available:

            return (
                candidate.strftime("%Y%m%d"),
                f"{hour:02d}00"
            )

    previous = available - datetime.timedelta(days=1)

    return previous.strftime("%Y%m%d"), "2300"


# ==========================================
# 9. 3일간 예보 조회
# ==========================================

def get_forecast(nx, ny):

    now = datetime.datetime.now(KST)

    base_date, base_time = get_base_time(now)

    items = call_kma(
        "getVilageFcst",
        {
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    forecast = {}

    for item in items:

        key = item["fcstDate"] + item["fcstTime"]

        if key not in forecast:
            forecast[key] = {
                "date": item["fcstDate"],
                "time": item["fcstTime"]
            }

        forecast[key][item["category"]] = item["fcstValue"]

    return list(forecast.values())


# ==========================================
# 10. 날씨 코드 해석
# ==========================================

def get_sky(value):

    sky = {
        "1": "맑음 ☀️",
        "3": "구름 많음 ⛅",
        "4": "흐림 ☁️"
    }

    return sky.get(str(value), "정보 없음")


def get_pty(value):

    pty = {
        "0": "강수 없음",
        "1": "비 🌧️",
        "2": "비 또는 눈 🌨️",
        "3": "눈 ❄️",
        "4": "소나기 🌦️",
        "5": "빗방울 💧",
        "6": "빗방울과 눈날림 🌨️",
        "7": "눈날림 ❄️"
    }

    return pty.get(str(value), "정보 없음")


# ==========================================
# 11. 토끼의 날씨 조언
# ==========================================

def get_rabbit_advice(temp, sky, pty):

    if pty in ["3", "7"]:

        return (
            "🐰❄️",
            "눈이 오는 날이에요! 미끄러지지 않도록 조심하고 따뜻하게 입으세요!",
            "snow"
        )

    if pty in ["1", "2", "4", "5", "6"]:

        return (
            "🐰☂️",
            "비가 올 수 있어요! 외출할 때 우산을 챙겨 주세요!",
            "rain"
        )

    if temp >= 28:

        return (
            "🐰🪭",
            "오늘은 많이 더워요! 시원한 물을 챙기고 선풍기나 양산을 준비해 보세요!",
            "hot"
        )

    if temp <= 5:

        return (
            "🐰🧣",
            "오늘은 추워요! 따뜻한 외투와 목도리를 챙겨 입으세요!",
            "cold"
        )

    if sky == "4":

        return (
            "🐰☁️",
            "하늘이 흐린 날이에요! 외출 전에 날씨를 한 번 더 확인해 보세요!",
            "cloud"
        )

    if temp >= 20:

        return (
            "🐰🌷",
            "포근한 날씨예요! 가벼운 옷차림으로 산책하기 좋겠어요!",
            "sun"
        )

    return (
        "🐰🌼",
        "오늘은 비교적 선선한 날이에요! 기분 좋은 하루 보내세요!",
        "sun"
    )


# ==========================================
# 12. 시간대별 예보 정리
# ==========================================

def make_period_data(forecast):

    now = datetime.datetime.now(KST)

    today = now.date()

    days = [
        today,
        today + datetime.timedelta(days=1),
        today + datetime.timedelta(days=2)
    ]

    periods = {
        "아침 (06~09시)": [6, 9],
        "정오 (12~15시)": [12, 15],
        "저녁 (18~21시)": [18, 21]
    }

    result = []

    for day in days:

        day_str = day.strftime("%Y%m%d")

        for period_name, hours in periods.items():

            selected = []

            for item in forecast:

                if item["date"] != day_str:
                    continue

                hour = int(item["time"][:2])

                if hour < hours[0] or hour > hours[1]:
                    continue

                forecast_datetime = datetime.datetime.strptime(
                    item["date"] + item["time"],
                    "%Y%m%d%H%M"
                ).replace(tzinfo=KST)

                # 오늘 이미 지나간 시간은 제외
                if forecast_datetime < now:
                    continue

                selected.append(item)

            if not selected:
                continue

            temps = [
                float(x["TMP"])
                for x in selected
                if x.get("TMP") not in [None, "-"]
            ]

            pops = [
                int(x["POP"])
                for x in selected
                if x.get("POP") not in [None, "-"]
            ]

            sky_values = [
                x["SKY"]
                for x in selected
                if x.get("SKY") not in [None, "-"]
            ]

            pty_values = [
                x["PTY"]
                for x in selected
                if x.get("PTY") not in [None, "-"]
            ]

            sky = (
                max(set(sky_values), key=sky_values.count)
                if sky_values else None
            )

            pty = next(
                (x for x in pty_values if x != "0"),
                "0"
            )

            result.append({
                "날짜": day.strftime("%m월 %d일"),
                "요일": [
                    "월", "화", "수", "목", "금", "토", "일"
                ][day.weekday()],
                "시간": period_name,
                "기온": (
                    round(sum(temps) / len(temps), 1)
                    if temps else None
                ),
                "강수확률": max(pops) if pops else None,
                "하늘": get_sky(sky) if sky else "정보 없음",
                "강수형태": get_pty(pty)
            })

    return result


# ==========================================
# 13. 메인 화면
# ==========================================

set_weather_style("sun")

st.markdown(
    """
    <h1 class="weather-title">
        오늘의 날씨 🌤️
    </h1>
    <p class="sub-text">
        현재 날씨와 앞으로의 예보를 확인해 보세요.
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()

# 지역 선택
st.subheader("📍 지역 선택")

col1, col2 = st.columns(2)

with col1:

    province = st.selectbox(
        "시·도",
        list(REGIONS.keys()),
        key="province"
    )

with col2:

    district = st.selectbox(
        "시·군·구",
        REGIONS[province],
        key="district"
    )

search = st.button(
    "날씨 확인하기 🔍",
    use_container_width=True
)

if search:

    st.session_state["selected_location"] = (
        province,
        district
    )

# ==========================================
# 14. 날씨 데이터 출력
# ==========================================

if "selected_location" in st.session_state:

    province, district = st.session_state["selected_location"]

    try:

        with st.spinner("날씨 정보를 불러오는 중입니다..."):

            lat, lon = get_location(province, district)

            nx, ny = convert_grid(lat, lon)

            current_temp = get_current_temperature(nx, ny)

            forecast = get_forecast(nx, ny)

        # 현재 시각과 가장 가까운 예보
        now = datetime.datetime.now(KST)

        future_items = []

        for item in forecast:

            forecast_time = datetime.datetime.strptime(
                item["date"] + item["time"],
                "%Y%m%d%H%M"
            ).replace(tzinfo=KST)

            if forecast_time >= now:
                future_items.append((forecast_time, item))

        nearest = (
            min(future_items, key=lambda x: x[0])[1]
            if future_items else None
        )

        current_sky = (
            nearest.get("SKY", "1")
            if nearest else "1"
        )

        current_pty = (
            nearest.get("PTY", "0")
            if nearest else "0"
        )

        rabbit, advice, kind = get_rabbit_advice(
            current_temp,
            current_sky,
            current_pty
        )

        set_weather_style(kind)

        # 지역과 날짜
        st.markdown(
            f"""
            <p class="sub-text">
                📍 {province} {district}
            </p>
            """,
            unsafe_allow_html=True
        )

        # 현재 기온
        st.markdown(
            f"""
            <div class="weather-card">
                <div style="font-size:20px;color:#70879B;">
                    현재 기온
                </div>
                <div class="temperature">
                    {current_temp:.1f}℃
                </div>
                <div class="sub-text">
                    {now.strftime("%Y년 %m월 %d일 %H:%M")}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # 토끼 조언
        st.markdown(
            f"""
            <div class="rabbit">
                {rabbit}
            </div>
            <div class="rabbit-message">
                {advice}
            </div>
            """,
            unsafe_allow_html=True
        )

        # 현재 날씨
        st.subheader("🌤️ 현재 날씨 정보")

        c1, c2 = st.columns(2)

        with c1:

            st.metric(
                "하늘 상태",
                get_sky(current_sky)
            )

        with c2:

            st.metric(
                "강수 형태",
                get_pty(current_pty)
            )

        st.divider()

        # 3일 예보
        st.subheader("📅 앞으로 3일간의 예보")

        period_data = make_period_data(forecast)

        if not period_data:

            st.warning(
                "아직 표시할 예보 자료가 없습니다. "
                "잠시 후 다시 확인해 주세요."
            )

        else:

            for day_index in range(3):

                day_items = period_data[
                    day_index * 3:(day_index + 1) * 3
                ]

                if not day_items:
                    continue

                date_text = day_items[0]["날짜"]
                weekday = day_items[0]["요일"]

                st.markdown(
                    f"### 🌷 {date_text} ({weekday}요일)"
                )

                cols = st.columns(3)

                for i, item in enumerate(day_items):

                    with cols[i]:

                        temp_text = (
                            f"{item['기온']}℃"
                            if item["기온"] is not None
                            else "정보 없음"
                        )

                        pop_text = (
                            f"{item['강수확률']}%"
                            if item["강수확률"] is not None
                            else "정보 없음"
                        )

                        st.markdown(
                            f"""
                            <div class="weather-card">

                                <div style="
                                    color:#526F8C;
                                    font-weight:bold;
                                    font-size:16px;
                                ">
                                    {item['시간']}
                                </div>

                                <div style="
                                    color:#405D78;
                                    font-size:29px;
                                    font-weight:800;
                                    margin:12px 0;
                                ">
                                    {temp_text}
                                </div>

                                <div style="color:#71869A;">
                                    ☁️ {item['하늘']}
                                </div>

                                <div style="color:#71869A;margin-top:8px;">
                                    🌧️ {item['강수형태']}
                                </div>

                                <div style="color:#71869A;margin-top:8px;">
                                    💧 강수확률 {pop_text}
                                </div>

                            </div>
                            """,
                            unsafe_allow_html=True
                        )

        st.divider()

        st.markdown(
            """
            <p style="
                text-align:center;
                color:#8296A8;
                line-height:2;
            ">
                자료 출처 : 기상청 단기예보 조회서비스<br>
                오늘도 좋은 하루 보내세요!
            </p>
            """,
            unsafe_allow_html=True
        )

    except Exception as e:

        st.error("날씨 정보를 불러오지 못했습니다.")

        st.info(
            "API 인증키, 지역 좌표, 인터넷 연결 및 "
            "기상청 API 사용 승인을 확인해 주세요."
        )

        st.caption(
            f"오류 종류: {type(e).__name__}"
        )

else:

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:55px 15px;
            background:rgba(255,255,255,0.7);
            border-radius:25px;
            margin-top:25px;
        ">

            <div style="font-size:90px;">
                🐰
            </div>

            <h3 style="color:#627D94;">
                오늘 날씨를 확인해 보세요.
            </h3>

            <p style="color:#8499AC;">
                위에서 지역을 선택하고<br>
                날씨 확인하기 버튼을 눌러 주세요.
            </p>

        </div>
        """,
        unsafe_allow_html=True
    )
