import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

# הגדרות תצוגה לעברית
st.set_page_config(layout="wide", page_title="מערכת ניהול משמרות")
st.markdown("""
    <style>
    .main { direction: rtl; text-align: right; }
    div.stButton > button { width: 100%; }
    </style>
    """, unsafe_allow_html=True)


@st.cache_data
def load_data():
    file_path = 'מערכת ניהול משמרות.xlsx'
    employees = pd.read_excel(file_path, sheet_name='tblEmployees')
    schedule_init = pd.read_excel(file_path, sheet_name='tblShiftSchedule')
    schedule_init['DATE'] = pd.to_datetime(schedule_init['DATE'])
    return employees, schedule_init


def calculate_shift(emp_num, target_date, schedule_init):
    # מציאת נתוני הבסיס
    row = schedule_init[schedule_init['EMP_NUM'] == emp_num].iloc[0]
    start_date = row['DATE'].date()
    initial_shift = str(row['SHIFT_STAT']).strip()

    rolling_shifts = ['בוקר', 'צהריים', 'ערב']

    if initial_shift not in rolling_shifts:
        return initial_shift

    # חישוב הסבב
    weeks_passed = (target_date - start_date).days // 7
    initial_idx = rolling_shifts.index(initial_shift)
    current_idx = (initial_idx + weeks_passed) % 3

    # חוקי שישי ושבת
    if target_date.weekday() == 4:  # שישי
        return 'בוקר' if rolling_shifts[current_idx] == 'בוקר' else 'חופש'
    if target_date.weekday() == 5:  # שבת
        return 'ערב' if rolling_shifts[current_idx] == 'ערב' else 'חופש'

    return rolling_shifts[current_idx]


def main():
    st.title("📋 לוח משמרות חכם - מבט שבועי")

    try:
        employees, schedule_init = load_data()
    except Exception as e:
        st.error(f"שגיאה בטעינת הקובץ: {e}")
        return

    col1, col2 = st.columns(2)
    with col1:
        chosen_date = st.date_input("בחר יום להצגת הלוח", datetime.now().date())

    # חישוב תחילת השבוע (ראשון)
    start_of_week = chosen_date - timedelta(days=(chosen_date.weekday() + 1) % 7)
    days_in_week = [start_of_week + timedelta(days=i) for i in range(7)]

    rows = []
    for _, emp in employees.iterrows():
        emp_data = {
            'שם עובד': emp['EMP_NAME'],
            'מספר עובד': emp['EMP_NUM']
        }

        for day in days_in_week:
            col_name = day.strftime('%d/%m (%a)')
            emp_data[col_name] = calculate_shift(emp['EMP_NUM'], day, schedule_init)

        rows.append(emp_data)

    df_final = pd.DataFrame(rows)

    # פונקציית צביעה מעודכנת
    def color_shifts(val):
        special_statuses = ['חופש', 'מילואים', 'מחלה', 'בטלה']
        if val in special_statuses:
            return 'background-color: #ffcccc'
        return ''

    # שימוש ב-.map במקום .applymap למניעת ה-AttributeError
    st.dataframe(df_final.style.map(color_shifts), use_container_width=True, hide_index=True)

    st.info("💡 המערכת פועלת! ניתן לשנות את התאריך למעלה כדי לראות שבועות קדימה.")


if __name__ == "__main__":
    main()