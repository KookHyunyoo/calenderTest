from __future__ import annotations

import calendar
from datetime import date, datetime
from typing import Any

import streamlit as st

from storage import COLORS, load_events, new_event_id, save_events

WEEKDAYS = ["일", "월", "화", "수", "목", "금", "토"]


def init_state() -> None:
    today = date.today()
    defaults = {
        "view_year": today.year,
        "view_month": today.month,
        "selected_date": today.isoformat(),
        "events": load_events(),
        "edit_id": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def persist() -> None:
    save_events(st.session_state.events)


def events_on(day_key: str) -> list[dict[str, Any]]:
    items = [e for e in st.session_state.events if e.get("date") == day_key]
    return sorted(items, key=lambda e: e.get("start_time", ""))


def count_on(day_key: str) -> int:
    return sum(1 for e in st.session_state.events if e.get("date") == day_key)


def set_view(year: int, month: int) -> None:
    st.session_state.view_year = year
    st.session_state.view_month = month


def shift_month(delta: int) -> None:
    y, m = st.session_state.view_year, st.session_state.view_month
    m += delta
    if m < 1:
        m, y = 12, y - 1
    elif m > 12:
        m, y = 1, y + 1
    set_view(y, m)


def go_today() -> None:
    today = date.today()
    set_view(today.year, today.month)
    st.session_state.selected_date = today.isoformat()


def upsert_event(event: dict[str, Any]) -> None:
    events = st.session_state.events
    idx = next((i for i, e in enumerate(events) if e["id"] == event["id"]), None)
    if idx is None:
        events.append(event)
    else:
        events[idx] = event
    st.session_state.events = events
    persist()


def delete_event(event_id: str) -> None:
    st.session_state.events = [e for e in st.session_state.events if e["id"] != event_id]
    persist()
    st.session_state.edit_id = None


def render_calendar() -> None:
    year = st.session_state.view_year
    month = st.session_state.view_month
    today_key = date.today().isoformat()
    selected = st.session_state.selected_date

    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdatescalendar(year, month)

    header_cols = st.columns(7)
    for i, col in enumerate(header_cols):
        label = WEEKDAYS[i]
        style = ""
        if i == 0:
            style = "color:#dc2626;"
        elif i == 6:
            style = "color:#2563eb;"
        col.markdown(f"<div style='text-align:center;font-weight:600;{style}'>{label}</div>", unsafe_allow_html=True)

    for week in weeks:
        cols = st.columns(7)
        for col, day in zip(cols, week):
            in_month = day.month == month
            key = day.isoformat()
            count = count_on(key) if in_month else 0
            label = str(day.day)
            if in_month and key == today_key:
                label = f"● {day.day}"
            if in_month and count:
                label += f" ({count})"

            disabled = not in_month
            btn_type = "primary" if in_month and key == selected else "secondary"
            if col.button(
                label,
                key=f"day_{year}_{month}_{key}",
                disabled=disabled,
                type=btn_type,
                use_container_width=True,
            ):
                st.session_state.selected_date = key
                st.session_state.edit_id = None
                st.rerun()


def render_event_form() -> None:
    selected = st.session_state.selected_date
    edit_id = st.session_state.edit_id
    existing = next((e for e in st.session_state.events if e["id"] == edit_id), None) if edit_id else None

    st.subheader("일정 추가" if not existing else "일정 수정")
    with st.form("event_form", clear_on_submit=not existing):
        title = st.text_input("제목", value=existing["title"] if existing else "")
        c1, c2 = st.columns(2)
        with c1:
            start_time = st.time_input(
                "시작",
                value=datetime.strptime(existing["start_time"], "%H:%M").time()
                if existing
                else datetime.strptime("09:00", "%H:%M").time(),
            )
        with c2:
            end_time = st.time_input(
                "종료",
                value=datetime.strptime(existing["end_time"], "%H:%M").time()
                if existing
                else datetime.strptime("10:00", "%H:%M").time(),
            )
        color = st.selectbox(
            "색상",
            options=list(COLORS.keys()),
            format_func=lambda k: COLORS[k],
            index=list(COLORS.keys()).index(existing["color"]) if existing else 0,
        )
        description = st.text_area("메모", value=existing.get("description", "") if existing else "")

        submitted = st.form_submit_button("저장", type="primary", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("제목을 입력해 주세요.")
            else:
                event = {
                    "id": existing["id"] if existing else new_event_id(),
                    "title": title.strip(),
                    "date": selected,
                    "start_time": start_time.strftime("%H:%M"),
                    "end_time": end_time.strftime("%H:%M"),
                    "description": description.strip(),
                    "color": color,
                }
                upsert_event(event)
                st.session_state.edit_id = None
                st.success("저장했습니다.")
                st.rerun()

    if existing:
        if st.button("이 일정 삭제", type="secondary"):
            delete_event(existing["id"])
            st.rerun()
        if st.button("수정 취소"):
            st.session_state.edit_id = None
            st.rerun()


def render_event_list() -> None:
    selected = st.session_state.selected_date
    d = date.fromisoformat(selected)
    weekday = WEEKDAYS[(d.weekday() + 1) % 7]
    st.subheader(f"{d.month}월 {d.day}일 ({weekday})")

    items = events_on(selected)
    if not items:
        st.info("이 날에 등록된 일정이 없습니다.")
        return

    for event in items:
        color = event.get("color", "blue")
        with st.container(border=True):
            st.markdown(f"**{event['title']}**")
            st.caption(f"{event['start_time']} – {event['end_time']} · {COLORS.get(color, color)}")
            if event.get("description"):
                st.write(event["description"])
            if st.button("수정", key=f"edit_{event['id']}"):
                st.session_state.edit_id = event["id"]
                st.rerun()


def main() -> None:
    st.set_page_config(page_title="Calendar Planner", page_icon="📅", layout="wide")
    init_state()

    st.title("📅 Calendar Planner")
    st.caption("월별 캘린더로 일정을 관리하세요. 데이터는 `events.json`에 저장됩니다.")

    year = st.session_state.view_year
    month = st.session_state.view_month

    nav1, nav2, nav3, nav4, nav5 = st.columns([1, 4, 1, 1, 1])
    if nav1.button("‹ 이전", use_container_width=True):
        shift_month(-1)
        st.rerun()
    nav2.markdown(
        f"<h3 style='text-align:center;margin:0;'>{year}년 {month}월</h3>",
        unsafe_allow_html=True,
    )
    if nav3.button("다음 ›", use_container_width=True):
        shift_month(1)
        st.rerun()
    if nav4.button("오늘", use_container_width=True):
        go_today()
        st.rerun()

    left, right = st.columns([1.4, 1])
    with left:
        st.markdown("##### 캘린더")
        render_calendar()
    with right:
        render_event_list()
        st.divider()
        render_event_form()


if __name__ == "__main__":
    main()
