
import streamlit as st
import requests
import datetime
import math
import time
from urllib.parse import unquote

# -----------------------------------------
# 기본 설정
# -----------------------------------------
st.set_page_config(
    page_title="오늘도 토끼와 날씨 산책",
    page_icon="🐰",
    layout="wide"
)

API_URL = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0"

# -----------------------------------------
# 지역 목록
# -----------------------------------------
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
        "금정구", "강서구", "연제구", "수영구",
        "사상구", "기장군"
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
    "세종특별자치시": ["세종시"],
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

# -----------------------------------------
# 날씨용 CSS
# -----------------------------------------
def set_weather_style(kind):

    styles = {
        "sun": """
        linear-gradient(135deg,#BCEBFF,#FFF3C4);
        """,
        "hot": """
        linear-gradient(135deg,#FFE1B5,#FFD6C9);
        """,
        "cold": """
        linear-gradient(135deg,#D8EDFF,#E8E4FF);
        """,
        "rain": """
        linear-gradient(135deg,#B9CDE3,#DCE6F2);
        """,
        "snow": """
        linear-gradient(135deg,#E4F2FF,#F4F0FF);
        """,
        "cloud": """
        linear-gradient(135deg,#DDE7EE,#F4F5F8);
        """
    }

    bg = styles.get(kind, styles["sun"])

    st.markdown(f"""
    <style>
    .stApp {{
        background: {bg}
        background-attachment: fixed;
    }}

    .main .block-container {{
        padding-top: 2rem;
        max-width: 1100px;
    }}

    .weather-card {{
        background: rgba(255,255,255,0.75);
        padding: 25px;
        border-radius: 25px;
        box-shadow: 0 5px 20px rgba(100,120,150,0.08);
        margin-bottom: 15px;
        text-align: center;
    }}

    .rabbit {{
        font-size: 85px;
        text-align: center;
        margin: 5px;
    }}

    .rabbit-message {{
        background: rgba(255,255,255,0.9);
        border-radius: 20px;
        padding: 18px;
        text-align: center;
        font-size: 18px;
        color: #526477;
        margin: 10px 0 25px 0;
    }}

    .temperature {{
        font-size: 65px;
        font-weight: 800;
        color: #405B75;
        text-align: center;
    }}

    .sub-text {{
        text-align: center;
        color: #687D91;
        font-size: 16px;
    }}

    div[data-testid="stSelectbox"] {{
        background: rgba(255,255,255,0.65);
        border-radius: 12px;
        padding: 5px;
    }}

    </style>
    """, unsafe_allow_html=True)


# -----------------------------------------
# 기상청 격자 좌표 변환
# 위도, 경도 -> NX, NY
# -----------------------------------------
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


# -----------------------------------------
# 지역 좌표 찾기
# -----------------------------------------
@st.cache_data(ttl=86400)
def get_location(province, district):

    query = f"{district}, {province}, South Korea"

    url = "https://nominatim.openstreetmap.org/search"

    headers = {
        "User-Agent": "RabbitWeatherApp/1.0"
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
        timeout=15
    )

    response.raise_for_status()

    result = response.json()

    if not result:
        raise ValueError(
            "지역의 좌표를 찾지 못했습니다. 다른 지역을 선택해 주세요."
        )

    lat = float(result[0]["lat"])
    lon = float(result[0]["lon"])

    return lat, lon


# -----------------------------------------
# API 발표 시각 계산
# -----------------------------------------
def get_base_time(now):

    # 단기예보는 02,05,08,11,14,17,20,23시 발표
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
            return candidate.strftime("%Y%m%d"), f"{hour:02d}00"

    previous = available - datetime.timedelta(days=1)

    return previous.strftime("%Y%m%d"), "2300"


# -----------------------------------------
# 기상청 API 호출
# -----------------------------------------
def call_kma(endpoint, params):

    api_key = st.secrets["kma_api"]

    # URL 인코딩된 인증키와 일반 인증키 모두 대응
    api_key = unquote(str(api_key).strip())

    params["serviceKey"] = api_key
    params["dataType"] = "JSON"
    params["pageNo"] = 1
    params["numOfRows"] = 1000

    response = requests.get(
        f"{API_URL}/{endpoint}",
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    header = data.get("response", {}).get("header", {})

    if header.get("resultCode") != "00":
        raise ValueError(
            header.get("resultMsg", "기상청 API 오류")
        )

    return data["response"]["body"]["items"]["item"]


# -----------------------------------------
# 현재 기온 조회
# -----------------------------------------
def get_current_temperature(nx, ny):

    now = datetime.datetime.now()

    # 초단기실황은 매시 10분 이후 자료 이용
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

    raise ValueError("현재 기온 자료를 찾지 못했습니다.")


# -----------------------------------------
# 3일 예보 조회
# -----------------------------------------
def get_forecast(nx, ny):

    now = datetime.datetime.now()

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

        date = item["fcstDate"]
        hour = item["fcstTime"]

        key = date + hour

        if key not in forecast:
            forecast[key] = {
                "date": date,
                "time": hour
            }

        forecast[key][item["category"]] = item["fcstValue"]

    return list(forecast.values())


# -----------------------------------------
# 날씨 코드 해석
# -----------------------------------------
def get_sky(value):

    sky = {
        "1": "맑음 ☀️",
        "3": "구름 많음 ⛅",
        "4": "흐림 ☁️"
    }

    return sky.get(str(value), "정보 없음")


def get_pty(value):

    pty = {
        "0": "없음",
        "1": "비 🌧️",
        "2": "비/눈 🌨️",
        "3": "눈 ❄️",
        "4": "소나기 🌦️",
        "5": "빗방울 💧",
        "6": "빗방울/눈날림 🌨️",
        "7": "눈날림 ❄️"
    }

    return pty.get(str(value), "없음")


# -----------------------------------------
# 토끼 캐릭터 조언
# -----------------------------------------
def get_rabbit_advice(temp, sky, pty):

    if pty in ["3", "7"]:
        return (
            "🐰❄️",
            "눈이 오는 날이에요! 미끄러지지 않게 조심하고 따뜻하게 입어요!"
        ), "snow"

    if pty in ["1", "2", "4", "5", "6"]:
        return (
            "🐰☂️",
            "비가 올 수 있어요! 외출할 때 우산을 꼭 챙겨 주세요!"
        ), "rain"

    if temp >= 28:
        return (
            "🐰🪭",
            "오늘은 많이 더워요! 시원한 물을 챙기고 햇볕을 조심해요!"
        ), "hot"

    if temp <= 5:
        return (
            "🐰🧣",
            "오늘은 추워요! 따뜻한 외투와 목도리를 챙겨 입어요!"
        ), "cold"

    if sky == "4":
        return (
            "🐰☁️",
            "하늘이 흐린 날이에요! 기분만큼은 맑게 보내요!"
        ), "cloud"

    if temp >= 20:
        return (
            "🐰🌷",
            "포근한 날씨예요! 가벼운 옷차림으로 산책해 봐요!"
        ), "sun"

    return (
        "🐰🌼",
        "오늘은 무난한 날씨예요! 기분 좋은 하루 보내세요!"
    ), "sun"


# -----------------------------------------
# 시간대별 예보 정리
# -----------------------------------------
def make_period_data(forecast):

    now = datetime.datetime.now()
    today = now.date()

    days = [
        today,
        today + datetime.timedelta(days=1),
        today + datetime.timedelta(days=2)
    ]

    periods = {
        "아침 (06~09시)": [6, 7, 8, 9],
        "정오 (12~15시)": [12, 13, 14, 15],
        "저녁 (18~21시)": [18, 19, 20, 21]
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

                if hour in hours:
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

            # 해당 시간대에서 가장 자주 나타난 상태 선택
            sky = (
                max(set(sky_values), key=sky_values.count)
                if sky_values else "1"
            )

            # 비나 눈이 한 번이라도 예보되면 해당 형태 표시
            pty = next(
                (x for x in pty_values if x != "0"),
                "0"
            )

            result.append({
                "날짜": day.strftime("%m월 %d일"),
                "요일": ["월", "화", "수", "목", "금", "토", "일"][day.weekday()],
                "시간": period_name,
                "기온": round(sum(temps) / len(temps), 1) if temps else None,
                "강수확률": max(pops) if pops else None,
                "하늘": get_sky(sky),
                "강수형태": get_pty(pty)
            })

    return result


# =========================================
# 메인 화면
# =========================================

st.markdown(
    """
    <h1 style="text-align:center;color:#526F8C;">
        🐰 오늘도 토끼와 날씨 산책
    </h1>
    <p style="text-align:center;color:#7890A5;">
        오늘의 날씨를 토끼가 알려드릴게요!
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()

# 지역 선택
st.subheader("📍 날씨를 확인할 지역")

col1, col2 = st.columns(2)

with col1:
    province = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

with col2:
    district = st.selectbox(
        "시·군·구 선택",
        REGIONS[province]
    )

st.markdown("")

search = st.button(
    "🐰 오늘의 날씨 확인하기",
    use_container_width=True
)

# 검색 결과는 지역이 바뀌어도 마지막 검색 내용을 보여주도록 저장
if search:
    st.session_state["selected_location"] = (province, district)

if "selected_location" in st.session_state:

    province, district = st.session_state["selected_location"]

    with st.spinner("🐰 토끼가 날씨를 알아보러 가는 중이에요..."):

        try:

            lat, lon = get_location(province, district)

            nx, ny = convert_grid(lat, lon)

            current_temp = get_current_temperature(nx, ny)

            forecast = get_forecast(nx, ny)

            # 현재 시각에 가까운 예보에서 하늘 상태 확인
            now = datetime.datetime.now()

            nearest = sorted(
                forecast,
                key=lambda x: abs(
                    (
                        datetime.datetime.strptime(
                            x["date"] + x["time"],
                            "%Y%m%d%H%M"
                        ) - now
                    ).total_seconds()
                )
            )

            current_sky = nearest[0].get("SKY", "1")
            current_pty = nearest[0].get("PTY", "0")

            rabbit, advice, kind = get_rabbit_advice(
                current_temp,
                current_sky,
                current_pty
            )

            set_weather_style(kind)

            st.markdown(
                f"""
                <p class="sub-text">
                    📍 {province} {district}
                </p>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="weather-card">',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="temperature">{current_temp:.1f}℃</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<p class="sub-text">현재 기온 · {datetime.datetime.now().strftime("%Y년 %m월 %d일 %H:%M")}</p>',
                unsafe_allow_html=True
            )

            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(
                f"""
                <div class="rabbit">{rabbit}</div>
                <div class="rabbit-message">
                    {advice}
                </div>
                """,
                unsafe_allow_html=True
            )

            # 현재 날씨
            st.subheader("🌤️ 지금 날씨")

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
            st.subheader("📅 앞으로 3일간의 날씨")

            period_data = make_period_data(forecast)

            if not period_data:
                st.warning("아직 예보 자료가 없습니다.")
            else:

                for day in range(3):

                    day_items = period_data[
                        day * 3:(day + 1) * 3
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

                            st.markdown(
                                '<div class="weather-card">',
                                unsafe_allow_html=True
                            )

                            st.markdown(
                                f"**{item['시간']}**"
                            )

                            temp_text = (
                                f"{item['기온']}℃"
                                if item["기온"] is not None
                                else "정보 없음"
                            )

                            st.markdown(
                                f'<div style="font-size:30px;font-weight:bold;color:#526F8C;">{temp_text}</div>',
                                unsafe_allow_html=True
                            )

                            st.markdown(
                                f"☁️ {item['하늘']}"
                            )

                            st.markdown(
                                f"🌧️ {item['강수형태']}"
                            )

                            pop_text = (
                                f"{item['강수확률']}%"
                                if item["강수확률"] is not None
                                else "정보 없음"
                            )

                            st.markdown(
                                f"💧 강수확률 {pop_text}"
                            )

                            st.markdown("</div>", unsafe_allow_html=True)

                st.caption(
                    "※ 시간대별 기온은 해당 시간대 예보의 평균값이며, "
                    "강수확률은 해당 시간대의 최댓값입니다."
                )

            st.divider()

            st.markdown(
                """
                <p style="text-align:center;color:#8296A8;">
                    🐰 오늘도 토끼와 함께 행복한 하루 보내세요!<br>
                    자료 출처: 기상청 단기예보 조회서비스
                </p>
                """,
                unsafe_allow_html=True
            )

        except Exception as e:

            st.error(
                "날씨 정보를 불러오지 못했어요."
            )

            st.info(
                "API 인증키, 인터넷 연결, 지역 좌표 또는 "
                "기상청 API 사용 승인 상태를 확인해 주세요."
            )

            st.caption(f"오류 내용: {e}")

else:

    set_weather_style("sun")

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:55px 15px;
            background:rgba(255,255,255,0.65);
            border-radius:25px;
            margin-top:25px;
        ">
            <div style="font-size:100px;">🐰</div>
            <h3 style="color:#627D94;">
                오늘 날씨가 궁금한가요?
            </h3>
            <p style="color:#8499AC;">
                위에서 지역을 선택하고<br>
                날씨 확인 버튼을 눌러 주세요!
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
