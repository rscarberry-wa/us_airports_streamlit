import streamlit as st
import numpy as np
import pydeck as pdk
import vega_datasets

st.set_page_config(
    page_title="US Airports",
    page_icon="✈️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #e8dfdd;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner="Loading airports data...")
def load_data():
    data = vega_datasets.data.airports().copy()
    data["state"] = data["state"].fillna("-")
    return data


@st.cache_data
def get_states(_data):
    states = _data["state"].unique()
    return np.sort(states)

if __name__ == "__main__":

    st.title("✈️ US Airports")

    st.markdown("#### Explore the US airports dataset of Vega Datasets using Streamlit")

    airports = load_data()
    state_options = get_states(airports)
    selected_state = st.selectbox("Select a state", options=state_options, key="state_selection", index=0)

    filtered_airports = airports[airports["state"] == selected_state].copy().sort_values(
        by=["city", "name"]).reset_index(drop=True)

    st.subheader(f"Airport Data")
    col1, col2 = st.columns(2)
    with col1:
        event = st.dataframe(
            filtered_airports[["iata", "name", "city"]],
            width='stretch',
            height=500,
            on_select="rerun",
            selection_mode="single-row",
        )
        selected_rows = event.selection.rows

    with col2:
        if selected_rows:
            selected_index = selected_rows[0]
            selected_airport = filtered_airports.iloc[selected_index]

            view_state = pdk.ViewState(
                latitude=float(selected_airport["latitude"]),
                longitude=float(selected_airport["longitude"]),
                zoom=11,
                pitch=0,
            )

            selected_airport_df = filtered_airports.iloc[[selected_index]].copy()

            layer = pdk.Layer(
                "ScatterplotLayer",
                data=selected_airport_df,
                get_position="[longitude, latitude]",
                get_radius=500,
                get_fill_color=[255, 0, 0, 180],
                pickable=True,
            )

            st.pydeck_chart(
                pdk.Deck(
                    map_provider="carto",
                    map_style="light",
                    initial_view_state=view_state,
                    layers=[layer],
                    tooltip={"text": "{name}\n{city}, {state}"},
                ),
                key=f"airport_map_{selected_airport['iata']}",
            )
        else:
            st.map(filtered_airports)
