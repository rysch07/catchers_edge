import streamlit as st
from auth import require_auth
from supabase_client import get_supabase_client, get_video_bucket_name

def get_user_team_id(supabase, user_id):
    res = supabase.table("team_members").select("team_id").eq("user_id", user_id).limit(1).execute()
    if res.data:
        return res.data[0]["team_id"]
    return None

def main():
    user = require_auth()
    supabase = get_supabase_client()
    bucket = get_video_bucket_name()

    team_id = get_user_team_id(supabase, user["id"])
    if not team_id:
        st.info("You are not on a team yet.")
        return

    st.title("Video Library")

    players = supabase.table("players").select("id,name").eq("team_id", team_id).execute().data
    player_map = {p["id"]: p["name"] for p in players}

    vids = supabase.table("videos").select("*").eq("team_id", team_id).order("created_at", desc=True).execute().data
    if not vids:
        st.info("No videos yet.")
        return

    for v in vids:
        player_name = player_map.get(v["player_id"], "Unknown")
        st.markdown(f"**{player_name}** – {v['category']} – {v['created_at']}")
        if v.get("notes"):
            st.write(v["notes"])

        # signed URL
        res = supabase.storage.from_(bucket).create_signed_url(v["storage_path"], 60*60)
        url = res.get("signedURL") or res.get("signed_url")
        if url:
            st.video(url)
        st.markdown("---")

if __name__ == "__main__":
    main()