import streamlit as st
import pandas as pd
from auth import require_auth
from supabase_client import get_supabase_client
from utils import outs_to_ip, compute_metrics

def get_user_team_id(supabase, user_id):
    res = (
        supabase.table("team_members")
        .select("team_id")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )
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

    st.title("Player Profile")

    players = (
        supabase.table("players")
        .select("id,name,position")
        .eq("team_id", team_id)
        .order("name")
        .execute()
        .data
    )
    if not players:
        st.info("No players yet.")
        return

    player_map = {f"{p['name']} ({p.get('position','')})": p["id"] for p in players}
    label = st.selectbox("Select player", list(player_map.keys()))
    player_id = player_map[label]

    # Basic info
    player = next(p for p in players if p["id"] == player_id)
    st.subheader(player["name"])
    st.caption(player.get("position", ""))

    # Catcher stints for this player as catcher
    st.markdown("### Catching Performance")

    stints = (
        supabase.table("catcher_stints")
        .select("*, pitcher_appearances(game_id), games!inner(date,opponent)")
        .eq("catcher_id", player_id)
        .execute()
        .data
    )

    if not stints:
        st.info("No catching data yet.")
    else:
        df = pd.DataFrame(stints)
        df["IP"] = df["outs"].apply(outs_to_ip)
        df["Game"] = df["games"].apply(lambda g: f"{g.get('date','')} vs {g.get('opponent','')}")
        st.dataframe(df[["Game","IP","er","h","bb","k","sb","cs","big_inning"]])

        agg = (
            df.groupby(lambda _: 0)
            .agg(
                outs=("outs","sum"),
                er=("er","sum"),
                h=("h","sum"),
                bb=("bb","sum"),
                k=("k","sum"),
                sb=("sb","sum"),
                cs=("cs","sum"),
                big_innings=("big_inning","sum"),
            )
            .reset_index(drop=True)
        )
        metrics = compute_metrics(agg, outs_col="outs")
        st.markdown("#### Summary as Catcher")
        st.dataframe(metrics)

    # Videos
    st.markdown("### Player Videos")

    vids = (
        supabase.table("videos")
        .select("*")
        .eq("team_id", team_id)
        .eq("player_id", player_id)
        .order("created_at", desc=True)
        .execute()
        .data
    )

    if not vids:
        st.info("No videos for this player yet.")
    else:
        from supabase_client import get_video_bucket_name
        bucket = get_video_bucket_name()
        for v in vids:
            st.markdown(f"**{v['category']}** — {v['created_at']}")
            if v.get("notes"):
                st.write(v["notes"])
            res = supabase.storage.from_(bucket).create_signed_url(v["storage_path"], 60*60)
            url = res.get("signedURL") or res.get("signed_url")
            if url:
                st.video(url)
            st.markdown("---")

if __name__ == "__main__":
    main()