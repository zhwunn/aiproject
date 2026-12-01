
import streamlit as st
from openai import OpenAI
from docx import Document
from io import BytesIO
from datetime import datetime
import re
import uuid

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="소감문 도우미",
    page_icon="🌷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. 디자인 CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #FFF9FC;
}

.main .block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #936B8A !important;
}

p, label, span {
    color: #665866;
}

div[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #F2DCEB;
    border-radius: 18px;
    padding: 22px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 18px;
}

.stButton > button {
    background-color: #EBCDE1;
    color: #694D65;
    border: none;
    border-radius: 12px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button:hover {
    background-color: #DDB9D4;
    color: white;
}

.stDownloadButton > button {
    background-color: #E8DDF4;
    color: #655478;
    border: none;
    border-radius: 12px;
    min-height: 42px;
}

div[data-baseweb="select"] > div {
    border-radius: 12px;
}

input, textarea {
    border-radius: 10px !important;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

.small-caption {
    color: #A58CA2;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. 핵심 단어 20개
# ==========================================

word_groups = {
    "🌱 깨달음과 배움": {
        "성찰하다": "자신의 마음이나 행동을 깊이 반성하고 살피다.",
        "통찰력": "예리한 관찰력으로 사물의 본질을 꿰뚫어 보는 힘.",
        "일깨우다": "깨우쳐 알게 하거나 정신을 차리게 하다.",
        "내면화하다": "외부의 가치나 지식을 자기 자신의 것으로 깊이 받아들이다.",
        "지평을 넓히다": "생각이나 활동의 범위를 한층 더 크게 확장하다."
    },
    "💗 감동과 인상": {
        "울림": "마음속에 깊이 남는 감동이나 여운.",
        "여운": "일이 끝난 뒤에도 여전히 남아 있는 감정이나 분위기.",
        "각인되다": "머릿속이나 마음속에 잊히지 않을 정도로 깊이 새겨지다.",
        "경외감": "공경하면서 두려워하는 숭고한 감정.",
        "전율": "무섭거나 감동하여 몸이 떨리는 느낌."
    },
    "🌷 변화와 다짐": {
        "전환점": "어떤 상태나 방향이 다른 것으로 바뀌는 계기.",
        "원동력": "어떤 일을 추진해 나가는 근본적인 힘.",
        "매진하다": "어떤 일에 온 정신과 힘을 다하여 힘쓰다.",
        "도약하다": "더 높은 단계로 발전하거나 뛰어오르다.",
        "실천하다": "생각한 바를 실제로 행동에 옮기다."
    },
    "🧸 과정과 태도": {
        "고군분투하다": "남의 도움을 받지 않고 힘에 벅찬 일을 잘 해내려고 온 힘을 다해 애쓰다.",
        "시행착오": "여러 번의 실패를 거듭하면서 올바른 방법을 찾아가는 과정.",
        "유대감": "서로 밀접하게 연결되어 있다고 느끼는 마음.",
        "몰입하다": "어떤 일에 깊이 파고들어 빠지다.",
        "값지다": "매우 보람 있고 가치가 크다."
    }
}

all_words = {
    word: meaning
    for group in word_groups.values()
    for word, meaning in group.items()
}


# ==========================================
# 4. 세션 상태 초기화
# ==========================================

defaults = {
    "history": [],
    "generated_pair": None,
    "final_selected": False,
    "final_editor": "",
    "current_record_id": None,
    "selected_version": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 5. OpenAI 연결
# ==========================================

def get_client():
    try:
        api_key = st.secrets["gpt_api"]
        return OpenAI(api_key=api_key)
    except Exception:
        st.error(
            "API 키를 찾을 수 없어요. "
            "Streamlit Cloud의 Secrets에 "
            "gpt_api가 등록되어 있는지 확인해 주세요."
        )
        return None


MODEL = "gpt-5.5"


# ==========================================
# 6. AI 소감문 생성 함수
# ==========================================

def generate_essay(
    client,
    education,
    education_detail,
    personal_feeling,
    selected_words,
    length,
    tone,
    version
):
    word_info = "\n".join(
        [
            f"- {word}: {all_words[word]}"
            for word in selected_words
        ]
    )

    if version == "A":
        style_instruction = """
학생이 직접 교육을 듣고 작성한 것처럼 자연스럽고 진솔하게 작성한다.
과장된 표현이나 지나치게 어려운 문장을 피한다.
교육을 통해 느낀 점과 앞으로의 태도를 중심으로 작성한다.
"""
    else:
        style_instruction = """
수준 높은 어휘와 표현을 활용하여 완성도 높은 소감문을 작성한다.
성찰, 배움, 변화, 실천의 의미가 잘 드러나도록 한다.
문장 간의 연결이 자연스럽고 논리적이어야 한다.
"""

    prompt = f"""
너는 한국어 교육 소감문 작성 전문가이다.

다음 정보를 바탕으로 교육 소감문을 작성해라.

[교육명]
{education}

[교육 내용]
{education_detail if education_detail.strip() else "별도의 교육 내용 입력 없음"}

[개인 소감]
{personal_feeling if personal_feeling.strip() else "별도의 개인 소감 입력 없음"}

[선택한 핵심 단어]
{word_info}

[목표 분량]
약 {length}자

[사용자가 선택한 전체 문체 방향]
{tone}

[이번 소감문의 스타일]
{style_instruction}

[작성 규칙]
1. 교육명과 관련된 소감문을 작성한다.
2. 선택한 단어를 문맥에 맞게 최대한 자연스럽게 활용한다.
3. 단어를 억지로 나열하거나 의미 없이 반복하지 않는다.
4. 교육 내용이나 개인 소감이 제공되었다면 적극적으로 반영한다.
5. 제공되지 않은 구체적인 경험이나 활동을 지어내지 않는다.
6. 도입, 교육을 통해 느낀 점, 배움과 변화, 앞으로의 다짐이 자연스럽게 연결되도록 한다.
7. 지나치게 상투적인 문장을 반복하지 않는다.
8. 실제 학생이 제출할 수 있는 자연스러운 한국어로 작성한다.
9. 소감문 본문만 출력한다. 제목, 설명, 안내 문구는 작성하지 않는다.
10. 목표 분량에 최대한 가깝게 작성한다.

지금 소감문을 작성해라.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "너는 교육 소감문을 전문적으로 작성하는 한국어 작문 도우미이다."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()


# ==========================================
# 7. AI 추가 수정 함수
# ==========================================

def revise_essay(client, original, instruction, length):
    prompt = f"""
다음은 사용자가 작성한 교육 소감문이다.

[기존 소감문]
{original}

[수정 요청]
{instruction}

[목표 분량]
약 {length}자

수정 규칙:
1. 기존 소감문의 핵심 의미와 사실을 유지한다.
2. 사용자가 요청한 사항을 반영한다.
3. 문장이 자연스럽게 연결되도록 한다.
4. 제공되지 않은 경험이나 사실을 새로 만들어내지 않는다.
5. 소감문 본문만 출력한다.
6. 수정된 완성본 전체를 출력한다.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "너는 한국어 소감문을 교정하고 개선하는 작문 전문가이다."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()


# ==========================================
# 8. TXT 및 Word 파일 생성
# ==========================================

def make_txt(text):
    return text.encode("utf-8-sig")


def make_word(education, text):
    doc = Document()

    doc.add_heading("교육 소감문", level=0)
    doc.add_paragraph(f"교육명: {education}")
    doc.add_paragraph(
        f"작성일: {datetime.now().strftime('%Y년 %m월 %d일')}"
    )

    doc.add_paragraph("")
    doc.add_paragraph(text)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return buffer.getvalue()


def safe_filename(name):
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = name.strip()
    return name[:40] or "소감문"


# ==========================================
# 9. 기록 관리 함수
# ==========================================

def update_current_history(text):
    record_id = st.session_state.current_record_id

    for record in st.session_state.history:
        if record["id"] == record_id:
            record["final"] = text
            record["updated"] = datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            )
            break


# ==========================================
# 10. 사이드바
# ==========================================

with st.sidebar:
    st.markdown("## 🌷 소감문 도우미")
    st.caption("나의 소감문 작성 기록")

    st.divider()

    if st.session_state.history:
        st.markdown("### 📚 이전 작성 기록")

        history_options = {
            f"{r['education']} · {r['date']}": r["id"]
            for r in st.session_state.history
        }

        selected_history = st.selectbox(
            "불러올 소감문",
            options=list(history_options.keys()),
            key="history_select"
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("📖 불러오기", use_container_width=True):
                record_id = history_options[selected_history]

                record = next(
                    r for r in st.session_state.history
                    if r["id"] == record_id
                )

                st.session_state.generated_pair = {
                    "A": record["A"],
                    "B": record["B"]
                }

                st.session_state.final_selected = True
                st.session_state.final_editor = record["final"]
                st.session_state.current_record_id = record["id"]
                st.session_state.selected_version = record["selected_version"]

                st.rerun()

        with col2:
            if st.button("🗑️ 삭제", use_container_width=True):
                record_id = history_options[selected_history]

                st.session_state.history = [
                    r for r in st.session_state.history
                    if r["id"] != record_id
                ]

                if st.session_state.current_record_id == record_id:
                    st.session_state.generated_pair = None
                    st.session_state.final_selected = False
                    st.session_state.final_editor = ""
                    st.session_state.current_record_id = None

                st.rerun()

    else:
        st.info("아직 작성한 소감문이 없어요.")

    st.divider()

    st.caption("💗 소감문 도우미와 함께 멋진 글을 완성해 보세요!")


# ==========================================
# 11. 메인 화면
# ==========================================

st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #FCEAF4, #F0E9FA);
        padding: 30px;
        border-radius: 22px;
        text-align: center;
        margin-bottom: 25px;
    ">
        <div style="font-size:42px;">🌷 ✨ 🌷</div>
        <h1 style="
            color:#956C91;
            font-size:38px;
            margin:10px 0;
        ">소감문 도우미</h1>
        <p style="
            color:#967E95;
            font-size:16px;
        ">나의 배움과 생각을 아름다운 글로 완성해 보세요.</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 12. 입력 화면
# ==========================================

st.markdown("## 📝 소감문 작성하기")
st.caption("교육 정보와 원하는 표현을 선택해 주세요.")

with st.form("essay_form"):

    education = st.text_input(
        "🌸 어떤 교육의 소감문인가요? *",
        placeholder="예: 인성 교육, 안전 교육, 진로 교육"
    )

    education_detail = st.text_area(
        "📖 교육 내용 및 기억에 남는 활동 (선택)",
        placeholder="교육에서 배운 내용이나 기억에 남는 활동을 입력해 주세요.",
        height=110
    )

    personal_feeling = st.text_area(
        "💗 나의 간단한 소감 (선택)",
        placeholder="교육을 듣고 느낀 점이나 생각을 자유롭게 입력해 주세요.",
        height=100
    )

    st.divider()

    st.markdown("### 💎 소감문 핵심 단어 선택")
    st.caption("최소 3개, 최대 15개까지 선택할 수 있어요.")

    selected_words = []

    for group_name, words in word_groups.items():
        with st.expander(group_name, expanded=True):
            selected = st.multiselect(
                f"{group_name} 단어",
                options=list(words.keys()),
                format_func=lambda x: f"{x} — {words[x]}",
                key=f"words_{group_name}",
                max_selections=15
            )
            selected_words.extend(selected)

    st.write(f"현재 선택한 단어: **{len(selected_words)}개 / 15개**")

    st.divider()

    st.markdown("### 🎨 소감문 설정")

    col1, col2 = st.columns(2)

    with col1:
        length = st.selectbox(
            "📏 소감문 분량",
            ["300", "500", "800", "1000"],
            index=1,
            format_func=lambda x: f"약 {x}자"
        )

    with col2:
        tone = st.selectbox(
            "✍️ 전체 문체 방향",
            [
                "균형 잡힌 문체",
                "학생다운 자연스러운 문체",
                "격식 있고 전문적인 문체"
            ]
        )

    st.caption(
        "두 가지 소감문은 선택한 문체 방향 안에서 서로 다른 스타일로 작성됩니다."
    )

    submit = st.form_submit_button(
        "✨ AI 소감문 2개 만들기",
        use_container_width=True
    )


# ==========================================
# 13. 소감문 생성 실행
# ==========================================

if submit:

    if not education.strip():
        st.error("교육명을 입력해 주세요.")

    elif len(selected_words) < 3:
        st.error("핵심 단어를 최소 3개 선택해 주세요.")

    elif len(selected_words) > 15:
        st.error("핵심 단어는 최대 15개까지 선택할 수 있어요.")

    else:
        client = get_client()

        if client is not None:
            try:
                with st.spinner("🌷 AI가 두 가지 소감문을 작성하고 있어요..."):

                    essay_a = generate_essay(
                        client,
                        education,
                        education_detail,
                        personal_feeling,
                        selected_words,
                        length,
                        tone,
                        "A"
                    )

                    essay_b = generate_essay(
                        client,
                        education,
                        education_detail,
                        personal_feeling,
                        selected_words,
                        length,
                        tone,
                        "B"
                    )

                st.session_state.generated_pair = {
                    "A": essay_a,
                    "B": essay_b
                }

                st.session_state.final_selected = False
                st.session_state.final_editor = ""
                st.session_state.current_record_id = None
                st.session_state.selected_version = None

                st.success("두 가지 소감문이 완성되었어요! 💗")

            except Exception as e:
                st.error(
                    "AI 소감문 작성 중 오류가 발생했어요. "
                    "API 키, 모델 접근 권한 및 사용량을 확인해 주세요."
                )
                st.exception(e)


# ==========================================
# 14. 두 가지 소감문 비교
# ==========================================

if (
    st.session_state.generated_pair is not None
    and not st.session_state.final_selected
):

    st.divider()
    st.markdown("## 💌 완성된 소감문 비교하기")

    st.caption("두 가지 스타일을 읽어보고 마음에 드는 글을 선택해 주세요.")

    pair = st.session_state.generated_pair

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🌷 소감문 A")
        st.caption("자연스럽고 진솔한 학생다운 표현")
        st.markdown(
            f"""
            <div style="
                background:#FFF0F6;
                border:1px solid #F2D2E3;
                border-radius:16px;
                padding:20px;
                min-height:260px;
                line-height:1.9;
                white-space:pre-wrap;
            ">{pair['A']}</div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown("### ✨ 소감문 B")
        st.caption("수준 높은 어휘와 격식 있는 표현")
        st.markdown(
            f"""
            <div style="
                background:#F4EFFB;
                border:1px solid #E0D4F1;
                border-radius:16px;
                padding:20px;
                min-height:260px;
                line-height:1.9;
                white-space:pre-wrap;
            ">{pair['B']}</div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    choice = st.radio(
        "💗 어떤 소감문을 최종 결과로 선택할까요?",
        ["A", "B"],
        horizontal=True,
        format_func=lambda x: (
            "🌷 소감문 A 선택"
            if x == "A"
            else "✨ 소감문 B 선택"
        )
    )

    if st.button(
        "💖 이 소감문을 최종 결과로 선택하기",
        use_container_width=True
    ):

        final_text = pair[choice]

        record = {
            "id": str(uuid.uuid4()),
            "education": education,
            "A": pair["A"],
            "B": pair["B"],
            "final": final_text,
            "selected_version": choice,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "updated": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        st.session_state.history.insert(0, record)
        st.session_state.history = st.session_state.history[:20]

        st.session_state.current_record_id = record["id"]
        st.session_state.final_editor = final_text
        st.session_state.final_selected = True
        st.session_state.selected_version = choice

        st.rerun()


# ==========================================
# 15. 최종 소감문 수정 및 저장
# ==========================================

if st.session_state.final_selected:

    st.divider()

    st.markdown("## 💗 나의 최종 소감문")

    if st.session_state.selected_version:
        st.success(
            f"소감문 {st.session_state.selected_version}을 선택했어요!"
        )

    # AI 수정 기능
    st.markdown("### ✨ AI에게 수정 요청하기")

    custom_instruction = st.text_input(
        "원하는 수정 내용을 입력해 주세요.",
        placeholder="예: 마지막 문단을 앞으로의 다짐으로 마무리해 줘."
    )

    revision_instruction = None

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🌷 더 자연스럽게", use_container_width=True):
            revision_instruction = "전체적으로 더 자연스럽고 부드럽게 다듬어 줘."

    with col2:
        if st.button("💎 더 전문적으로", use_container_width=True):
            revision_instruction = "어휘와 문장 표현을 더 격식 있고 전문적으로 바꿔 줘."

    with col3:
        if st.button("📝 분량 늘리기", use_container_width=True):
            revision_instruction = "기존 내용을 유지하면서 구체적인 설명을 추가해 분량을 늘려 줘."

    col4, col5 = st.columns(2)

    with col4:
        if st.button("💗 문장 다듬기", use_container_width=True):
            revision_instruction = "문장 간의 연결과 표현을 자연스럽게 교정해 줘."

    with col5:
        if st.button("🌱 마무리 강화하기", use_container_width=True):
            revision_instruction = "마지막 부분에 앞으로의 실천 의지와 다짐이 잘 드러나도록 수정해 줘."

    if st.button("✨ 직접 입력한 내용으로 수정하기", use_container_width=True):
        if custom_instruction.strip():
            revision_instruction = custom_instruction.strip()
        else:
            st.warning("수정 요청을 먼저 입력해 주세요.")

    if revision_instruction:

        client = get_client()

        if client is not None:
            try:
                with st.spinner("💗 소감문을 수정하고 있어요..."):

                    revised = revise_essay(
                        client,
                        st.session_state.final_editor,
                        revision_instruction,
                        "선택한 분량"
                    )

                st.session_state.final_editor = revised
                update_current_history(revised)

                st.success("소감문 수정이 완료되었어요!")

            except Exception:
                st.error("수정 중 오류가 발생했어요. 잠시 후 다시 시도해 주세요.")

    # 직접 편집
    st.markdown("### ✏️ 소감문 직접 편집")

    final_text = st.text_area(
        "아래 내용을 자유롭게 수정할 수 있어요.",
        key="final_editor",
        height=350
    )

    update_current_history(final_text)

    st.caption("💡 수정한 내용은 현재 세션의 작성 기록에도 반영됩니다.")

    # 파일 다운로드 및 복사
    st.markdown("### 📥 소감문 저장하기")

    st.caption("아래 소감문 상자의 오른쪽 위 복사 아이콘을 눌러 복사할 수 있어요.")

    st.code(final_text, language=None)

    filename = safe_filename(
        next(
            (
                r["education"]
                for r in st.session_state.history
                if r["id"] == st.session_state.current_record_id
            ),
            "소감문"
        )
    )

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📄 TXT 파일 다운로드",
            data=make_txt(final_text),
            file_name=f"{filename}_소감문.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col2:
        education_for_word = next(
            (
                r["education"]
                for r in st.session_state.history
                if r["id"] == st.session_state.current_record_id
            ),
            "교육 소감문"
        )

        st.download_button(
            "📝 Word 파일 다운로드",
            data=make_word(education_for_word, final_text),
            file_name=f"{filename}_소감문.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True
        )

    st.divider()

    if st.button("🌸 새로운 소감문 작성하기", use_container_width=True):
        st.session_state.generated_pair = None
        st.session_state.final_selected = False
        st.session_state.final_editor = ""
        st.session_state.current_record_id = None
        st.session_state.selected_version = None
        st.rerun()


# ==========================================
# 16. 하단 안내
# ==========================================

st.markdown(
    """
    <div style="
        background:#F8EDF5;
        border-radius:15px;
        padding:18px;
        text-align:center;
        margin-top:35px;
    ">
        <p style="color:#9B7A96; margin:0;">
            🌷 소감문 도우미 🌷
        </p>
        <p style="color:#B49AAF; font-size:13px;">
            나의 배움과 경험을 소중한 글로 기록해 보세요.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
