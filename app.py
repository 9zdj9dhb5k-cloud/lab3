import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='IMDb Dashboard', layout='wide')
st.title('Анализ фильмов IMDb')

@st.cache_data
def load_data():
    return pd.read_csv('imdb_clean.csv')

imdb = load_data()

st.sidebar.header('Фильтры')

genres = sorted(imdb['Main_Genre'].unique())
selected_genres = st.sidebar.multiselect('Жанры', genres, default=genres)

min_year = int(imdb['Released_Year'].min())
max_year = int(imdb['Released_Year'].max())
year_range = st.sidebar.slider('Диапазон лет', min_year, max_year, (min_year, max_year))

min_rating = st.sidebar.slider('Минимальный рейтинг', 0.0, 10.0, 5.0, 0.1)

filtered = imdb[
    (imdb['Main_Genre'].isin(selected_genres)) &
    (imdb['Released_Year'] >= year_range[0]) &
    (imdb['Released_Year'] <= year_range[1]) &
    (imdb['IMDB_Rating'] >= min_rating)
]

col1, col2, col3 = st.columns(3)
col1.metric('Количество фильмов', len(filtered))
avg_rating = round(filtered['IMDB_Rating'].mean(), 2) if len(filtered) > 0 else 0
col2.metric('Средний рейтинг', avg_rating)
total_gross = filtered['Gross'].sum()
col3.metric('Суммарные сборы', f'${total_gross:,.0f}')

if len(filtered) > 0:
    c1, c2 = st.columns(2)
    with c1:
        fig_hist = px.histogram(filtered, x='IMDB_Rating', title='Распределение рейтинга')
        st.plotly_chart(fig_hist)
    with c2:
        g_counts = filtered['Main_Genre'].value_counts().reset_index()
        g_counts.columns = ['Main_Genre', 'Count']
        fig_bar = px.bar(g_counts, x='Main_Genre', y='Count', title='Фильмы по жанрам')
        st.plotly_chart(fig_bar)

    fig_scatter = px.scatter(
        filtered,
        x='No_of_Votes',
        y='IMDB_Rating',
        color='Main_Genre',
        title='Зависимость рейтинга от голосов'
    )
    st.plotly_chart(fig_scatter)
else:
    st.warning('По выбранным фильтрам ничего не найдено.')

st.dataframe(filtered)
