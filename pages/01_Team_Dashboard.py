import streamlit as st
from auth import require_auth
from supabase_client import get_supabase_client

def get_user_team(supabase, user_id):
    res = (
        supabase.table("team_members")
        .select("role, teams(id,name,created_at,owner_id)")
        .eq("user_id", user_id)
        .execute()
    )
    if res.data:
        row = res.data[0]
        return row["teams"], row["role"]
    return None, None

def main():
    user = require_auth()
    supabase = get_supabase_client()

    team, role = get_user_team(supabase, user["id"])

    st.title("Team Dashboard")

    if not team:
        st.info("You are not on a team yet.")
        st.write("A coach can add you to a team in Supabase (team_members table) for now.")
        return

    st.subheader(f"Team: {team['name']}")
    st.caption(f"Role: {role}")

    # Basic counts
    players = (
        supabase.table("players")
        .select("id")
        .eq("team_id", team["id"])
        .execute()
        .data
    )
    games = (
        supabase.table("games")
        .select("id")
        .eq("team_id", team["id"])
        .execute()
        .data
    )
    videos = (
        supabase.table("videos")
        .select("id")
        .eq("team_id", team["id"])
        .execute()
        .data
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Players", len(players))
    with col2:
        st.metric("Games", len(games))
    with col3:
        st.metric("Videos", len(videos))

    st.markdown("---")
    st.subheader("Recent Games")

    recent_games = (
        supabase.table("games")
        .select("*")
        .eq("team_id", team["id"])
        .order("date", desc=True)
        .limit(5)
        .execute()
        .data
    )

    if not recent_games:
        st.info("No games recorded yet.")
    else:
        for g in recent_games:
            st.markdown(
                f"**Game {g.get('game_number','')} vs {g.get('opponent','')}** — {g.get('date','')}"
            )

if __name__ == "__main__":
    main()