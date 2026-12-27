import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Urban Pulse Dashboard",
                   page_icon="🏙️",
                   layout="wide")
st.sidebar.title("Urban Pulse")
page=st.sidebar.radio("Navigation",["Executive Overview",
                                    "Complaint Analytics",
                                    "Resolution Analytics",
                                    "Geographic Intelligence",
                                    "Data Explorer"
                                    ])

st.title("🏙️ Urban Pulse")
st.subheader("NYC 311 Citizen Complaint Intelligence & Resolution Analytics")

#load cleaned dataset
@st.cache_data
def load_data():
    df=pd.read_csv("urban_pulse_final_dataset.csv")
    return df
df=load_data()

df["created_date"]=pd.to_datetime(df["created_date"],errors="coerce")

st.sidebar.header("Filters")

borough_options=sorted(df["borough"].dropna().unique())
selected_borough=st.sidebar.selectbox(
    "Select Borough",["All Boroughs"]+borough_options)
filtered_df=df.copy()
if selected_borough != "All Boroughs":
    filtered_df=filtered_df[filtered_df["borough"]==selected_borough]

complaint_options=sorted(
    filtered_df["complaint_type"].dropna().unique()
)
selected_complaint=st.sidebar.selectbox(
    "Select Complaint Type",["All Complaints"]+complaint_options
)
if selected_complaint != "All Complaints":
    filtered_df=filtered_df[filtered_df["complaint_type"]== selected_complaint]

st.sidebar.subheader("Date Range")

min_date=df["created_date"].min().date()
max_date=df["created_date"].max().date()
date_range = st.sidebar.date_input(
    "Select Date Range",value=(min_date,max_date),min_value=min_date,max_value=max_date
)
if len(date_range)==2:
    start_date,end_date=date_range
    filtered_df=filtered_df[filtered_df["created_date"].dt.date.between(start_date,end_date)]

agency_options = sorted(filtered_df["agency"].dropna().unique())
selected_agency=st.sidebar.selectbox(
    "Select Agency",["All Agencies"]+agency_options)
if selected_agency != "All Agencies":
    filtered_df=filtered_df[filtered_df["agency"]==selected_agency]
if filtered_df.empty:
    st.warning("No complaints match the selected filters.")
    st.stop()

st.success("Dataset loaded successfully!")

if page == "Executive Overview":
    st.header("Executive Overview")
    st.caption(
        f"Showing {len(filtered_df):,} complaints  "
        f"from {len(df):,} total_records")
    
    st.header("Key Performance Indicators")
    total_requests=filtered_df["unique_key"].nunique()
    closed_requests=(filtered_df["is_closed"].astype(str).str.lower()=="true").sum()
    closure_rate=(closed_requests/total_requests*100 if total_requests >0 else 0)
    open_requests=total_requests-closed_requests
    valid_resolution=filtered_df["resolution_hours"].dropna()
    median_resolution=(f"{valid_resolution.median():.2f} hrs"
                       if not valid_resolution.empty else "N/A")
    over_72=((valid_resolution>72).sum()/len(valid_resolution)*100 if len(valid_resolution)>0 else 0)

    col1,col2,col3,col4,col5=st.columns(5)
    col1.metric("Total Requests",f"{total_requests:,}")
    col2.metric("Closure Rate",f"{closure_rate:.2f}%")
    col3.metric("Open Requests",f"{open_requests:,}")
    col4.metric("Median Resolution",median_resolution)
    col5.metric("Over 72 Hours",f"{over_72:.2f}%")
    
    st.subheader("Daily Complaint Trend")
    daily_counts=(filtered_df.groupby(
        filtered_df["created_date"]
        .dt.date)
        .size()
        .reset_index(name="Complaints")
        )
    daily_counts.columns=["Date","Complaints"]
    fig=px.line(daily_counts,
                x="Date",
                y="Complaints",
                markers=True,
                title="Daily NYC 311 Complaint Volume")
    st.plotly_chart(fig,width="stretch")
    
    st.subheader("Top 10 Complaint Categories")
    top_complaints=(filtered_df["complaint_type"]
                    .value_counts()
                    .head(10)
                    .reset_index())
    top_complaints.columns=["Complaint Type","Count"]
    fig2=px.bar(top_complaints,
                x="Count",
                y="Complaint Type",
                orientation="h",
                title="Most Reported Complaint Categories")
    fig2.update_layout(yaxis={"categoryorder":"total ascending"})
    st.plotly_chart(fig2,width="stretch")

    st.subheader("Agency Workload")
    agency_counts=(filtered_df["agency"]
                   .value_counts()
                   .head(10)
                   .reset_index())
    agency_counts.columns=["Agency","Count"]
    fig3=px.bar(agency_counts,
                x="Agency",
                y="Count",
                title="Top Agencies by Complaint Volume")
    st.plotly_chart(fig3,width="stretch")

    st.subheader("Borough Distribution")
    borough_counts=(filtered_df["borough"]
                       .value_counts()
                       .reset_index())
    borough_counts.columns=["Borough","Count"]
    fig4=px.bar(borough_counts,
                    x="Borough",
                    y="Count",
                    title="NYC 311 Complaints by Borough")
    st.plotly_chart(fig4,width="stretch")



                  
elif page == "Complaint Analytics":
    st.header("Complaint Analytics")
    st.subheader("Complaint Status Distribution")
    status_counts=(filtered_df["status"]
                   .value_counts()
                   .reset_index())
    status_counts.columns=["Status","Count"]
    fig5=px.bar(
        status_counts,
        x="Status",
        y="Count",
        title="Complaints by Status"
    )
    st.plotly_chart(fig5,width="stretch")

    st.subheader("Complaint Demand by Weekday and Hour")
    weekday_order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    weekday_hour=pd.crosstab(
        filtered_df["created_weekday"],
        filtered_df["created_hour"]
    )
    weekday_hour=weekday_hour.reindex(
        index=weekday_order,
        columns=range(24),
        fill_value=0
    )
    fig6 = px.imshow(weekday_hour,
                   labels={
                       "x":"Hour of Day",
                        "y":"Weekday",
                        "color":"Complaints"
                        },
                           aspect="auto",
                           color_continuous_scale="YlOrRd"
    )
    st.plotly_chart(fig6,width="stretch")

    st.subheader("Complaint Category Insights")
    category_counts=filtered_df["complaint_type"].value_counts()
    if not category_counts.empty:
        st.write("Most Reported Category:",
                 category_counts.idxmax()
                 )
        st.write("Number of Complaints:",
                 category_counts.max()
                 )
        st.write("Distinct Complaint Categories:",
                 filtered_df["complaint_type"].nunique()
                 )
        if filtered_df.empty:
            st.warning("No complaints match the selected filters.")
            st.stop()
elif page == "Resolution Analytics":
    st.header("Resolution Analytics")

    st.subheader("Median Resolution by Complaint Category")
    category_resolution=(filtered_df.groupby("complaint_type")["resolution_hours"]
                         .agg(["median","count"])
                         )
    category_resolution=category_resolution[category_resolution["count"]>=100]
    category_resolution=(category_resolution.sort_values(
        "median",ascending=False).head(10)
    )
    if category_resolution.empty:
        st.info("No categories meet the minimum 100 valid resolutions.")
    fig7 = px.bar(category_resolution
                  .reset_index(),
                  x="median",
                  y="complaint_type",
                  orientation="h",
                  title="Top 10 Categories by Median Resolution"
    )
    st.plotly_chart(fig7,width="stretch")

    st.subheader("Median Resolution by Agency")
    agency_resolution=(filtered_df.groupby("agency")["resolution_hours"]
                    .agg(["median","count"]))
    agency_resolution=agency_resolution[agency_resolution["count"]>=100]
    agency_resolution=(agency_resolution.sort_values("median",ascending=False))
    if agency_resolution.empty:
            st.info("No categories meet the minimum 100 valid resolutions.")
    fig8=px.bar(agency_resolution
                .reset_index(),
                x="median",
                y="agency",
                orientation="h",
                title="Median Resolution Time by Agency")
    fig8.update_layout(
         yaxis={"categoryorder":"total ascending"}
    )
    st.plotly_chart(fig8,width="stretch")

    st.subheader("Resolution Time Distribution")
    valid_resolution=filtered_df["resolution_hours"].dropna()
    if not valid_resolution.empty:
        fig9 = px.histogram(
            valid_resolution,
            nbins=40,
            title="Distribution of Complaint Resolution Hours",
            labels={"value":"Resolution Hours"}
        )
        fig9.update_layout(
            xaxis_title="Resolution Hours",
            yaxis_title="Number of Complaints",
            showlegend=False
        )
        st.plotly_chart(fig9,width="stretch")
    else:
        st.info("No valid resolution records available.")

    st.subheader("IQR-Based Outlier Analysis")
    resolution=filtered_df["resolution_hours"].dropna()
    if not resolution.empty:
        Q1=resolution.quantile(0.25)
        Q3=resolution.quantile(0.75)
        IQR=Q3-Q1
        lower_bound=Q1-1.5*IQR
        upper_bound=Q3+1.5*IQR
        outliers=resolution[(resolution<lower_bound)|(resolution>upper_bound)]
        outlier_percentage=(len(outliers)/len(resolution))*100
        col1,col2,col3=st.columns(3)
        col1.metric("IQR",f"{IQR:.2f}hrs")
        col2.metric("Outliers",f"{len(outliers):,}")
        col3.metric("Outlier Percentage",f"{outlier_percentage:.2f}%")
    else:
        st.info("No valid resolution records available.")

    st.subheader("Closure Rate by Borough")
    borough_closure=(filtered_df[filtered_df["borough"].notna() &
                    (filtered_df["borough"] != "Unspecified")]
                    .groupby("borough")["is_closed"]
                    .apply(lambda x:(x.astype(str).str.lower()=="true").mean()*100)
                    .reset_index(name="Closure Rate"))
    fig10=px.bar(borough_closure,
                 x="borough",
                 y="Closure Rate",
                 title="Recorded Closure Rate by Borough")
    
    fig10.update_layout(yaxis_range=[0,100])
    st.plotly_chart(fig10,width="stretch")
elif page == "Geographic Intelligence":
    st.header("Geographic Intelligence")

    st.subheader("NYC Complaint Locations")
    geo_data=filtered_df[filtered_df["valid_coordinates"].astype(str).str.lower()=="true"].copy()
    geo_data["latitude"]=pd.to_numeric(geo_data["latitude"],errors="coerce")
    geo_data["longitude"]=pd.to_numeric(geo_data["longitude"],errors="coerce")
    geo_data=geo_data.dropna(subset=["latitude","longitude"])
    st.write("Complaints with valid coordinates:",len(geo_data))
    if not geo_data.empty:
        map_data=geo_data.sample(
            n=min(10000,len(geo_data)),random_state=42
        )
        st.map(map_data[["latitude","longitude"]])
    else:
        st.info("No valid geographic records available")
elif page == "Data Explorer":
    st.header("Data Explorer")
    st.subheader("Search Complaint Records")
    search_id=st.text_input("Enter Complaint ID")
    explorer_df=filtered_df.copy()
    if search_id:
        explorer_df=explorer_df[explorer_df["unique_key"]
                                .astype(str)
                                .str.contains(search_id,regex=False,na=False)]

    st.subheader("Select Columns")
    default_columns=[
        "unique_key",
        "created_date",
        "complaint_type",
        "agency",
        "borough",
        "status",
        "resolution_hours"
    ]
    selected_columns=st.multiselect("Choose Columns",
                                    options=explorer_df.columns.tolist(),
                                    default=default_columns)

    st.write("Matching Records:",len(explorer_df))
    if selected_columns:
        st.dataframe(explorer_df[selected_columns],
                     width="stretch",hide_index=True)
    else:
        st.info("Select at least one column")

    csv_data=explorer_df[selected_columns].to_csv(index=False)
    st.download_button(label="Download Filtered CSV",data=csv_data,
                       file_name="urban_pulse_filtered.csv",
                       mime="text/csv")