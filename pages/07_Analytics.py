import streamlit as st
import pandas as pd
from auth import require_auth
from supabase_client import get_supabase_client
from utils import compute_metrics

def get_user_team_id(supabase, user_id):
    res = supabase.table("team_members").select("team_id").eq("user_id", user_id).limit(1).execute()
    if res.data:
        return res.data[0]["team_id"]
    return None

def main():
    user = require_auth()
    supabase = get_supabase_client()
    team_id = get_user_team_id(supabase, user["id"])
    if not team_id:
        st.info("You are not on a team yet.")
        return

    st.title("Catcher & Pitcher Analytics")

    apps = supabase.table("pitcher_appearances").select("* , games(date,opponent), players!pitcher_appearances_pitcher_id_fkey(name)").execute().data
    stints = supabase.table("catcher_stints").select("* , players!catcher_stints_catcher_id_fkey(name)").execute().data

    if not apps or not stints:
        st.info("No game data yet.")
        return

    stints_df = pd.DataFrame(stints)
    stints_df.rename(columns={"name": "catcher_name"}, inplace=True)

    catcher_group = stints_df.groupby("catcher_name").agg(
        outs=("outs","sum"),
        er=("er","sum"),
        h=("h","sum"),
        bb=("bb","sum"),
        k=("k","sum"),
        sb=("sb","sum"),
        cs=("cs","sum"),
        big_innings=("big_inning","sum"),
        stints=("id","count"),
    ).reset_index()

    catcher_metrics = compute_metrics(catcher_group, outs_col="outs")
    st.subheader("Catchers")
    st.dataframe(catcher_metrics.sort_values("ERA"))

if __name__ == "__main__":
    main()