import streamlit as st
from auth import require_auth
from supabase_client import get_supabase_client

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
        st.info("You are not on a team yet. Ask a coach to add you.")
        return

    st.title("Roster")

    with st.form("add_player"):
        name = st.text_input("Player name")
        position = st.text_input("Position (e.g., C, P, C/P)")
        submitted = st.form_submit_button("Add player")
        if submitted and name:
            supabase.table("players").insert({
                "team_id": team_id,
                "name": name,
                "position": position,
            }).execute()
            st.success("Player added.")

    players = supabase.table("players").select("*").eq("team_id", team_id).order("name").execute().data
    if not players:
        st.info("No players yet.")
        return

    for p in players:
        with st.expander(f"{p['name']} ({p.get('position','')})"):
            new_name = st.text_input("Name", value=p["name"], key=f"name_{p['id']}")
            new_pos = st.text_input("Position", value=p.get("position",""), key=f"pos_{p['id']}")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Save", key=f"save_{p['id']}"):
                    supabase.table("players").update({
                        "name": new_name,
                        "position": new_pos,
                    }).eq("id", p["id"]).execute()
                    st.success("Updated. Reload to see changes.")
            with col2:
                if st.button("Delete", key=f"del_{p['id']}"):
                    supabase.table("players").delete().eq("id", p["id"]).execute()
                    st.warning("Deleted. Reload to see changes.")

if __name__ == "__main__":
    main()