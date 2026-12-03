import plotly.express as px


def destination_counts(df):
    dest_counts = (df.groupby(["dest", "dest_name", "dest_lat", "dest_lon"]) .size().reset_index(name="flights") .sort_values("flights", ascending=False))
    return dest_counts


def chart3(dest_counts):
    fig = px.scatter_geo(dest_counts, lat="dest_lat", lon="dest_lon", size="flights", color="flights",
                         hover_name="dest_name",
                         hover_data={"dest": True, "flights": ":,", "dest_lat": False, "dest_lon": False},
                         size_max=40, color_continuous_scale="Viridis",
                         title="Chart 3: Destinations from New York, 2013 (bubble size = number of flights)")
    fig.update_geos(projection_type="natural earth", lataxis_range=[15, 65], lonaxis_range=[-165, -60],
                    showland=True, landcolor="whitesmoke", showcountries=True, showsubunits=True)
    fig.update_layout(height=600, margin=dict(l=0, r=0, t=50, b=0), coloraxis_colorbar_title="Flights")
    return fig
