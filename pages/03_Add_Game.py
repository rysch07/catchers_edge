import streamlit as st
from datetime import date
from auth import require_auth
from supabase_client import get_supabase_client
from utils import ip_to_outs

def get_user_team_id(supabase, user_id):
    res = supabase.table("team_members").select("team_id").eq("user_id", user_id).limit(1).execute()
    if res.data:
        return res.data[0]["team_id"]
    return None

def get_next_game_number(supabase, team_id):
    res = supabase.table("games").select("game_number").eq("team_id", team_id).order("game_number", desc=True).limit(1).execute()
    if res.data:
        return (res.data[0]["game_number"] or 0) + 1
    return 1

def main():
    user = require_auth()
    supabase = get_supabase_client()
    team_id = get_user_team_id(supabase, user["id"])
    if not team_id:
        st.info("You are not on a team yet.")
        return

    st.title("Add Game")

    players = supabase.table("players").select("id,name,position").eq("team_id", team_id).execute().data
    if not players:
        st.info("Add players to the roster first.")
        return

    player_options = {f"{p['name']} ({p.get('position','')})": p["id"] for p in players}

    with st.form("game_form"):
        game_number = st.number_input("Game #", min_value=1, step=1, value=get_next_game_number(supabase, team_id))
        game_date = st.date_input("Date", value=date.today())
        opponent = st.text_input("Opponent")

        st.subheader("Pitchers in this game")
        num_pitchers = st.number_input("Number of pitchers", min_value=1, max_value=10, value=1, step=1)

        pitchers_data = []
        for i in range(int(num_pitchers)):
            st.markdown(f"### Pitcher {i+1}")
            pitcher_label = st.selectbox(
                f"Pitcher {i+1}",
                list(player_options.keys()),
                key=f"pitcher_{i}"
            )
            pitcher_id = player_options[pitcher_label]

            num_stints = st.number_input(
                f"Number of catcher stints for pitcher {i+1}",
                min_value=1,
                max_value=10,
                value=1,
                step=1,
                key=f"stints_{i}"
            )

            stints = []
            for j in range(int(num_stints)):
                st.markdown(f"Stint {j+1}")
                catcher_label = st.selectbox(
                    f"Catcher (stint {j+1})",
                    list(player_options.keys()),
                    key=f"catcher_{i}_{j}"
                )
                catcher_id = player_options[catcher_label]
                ip_val = st.number_input(f"Innings (e.g., 2.1) – stint {j+1}", min_value=0.0, step=0.1, key=f"ip_{i}_{j}")
                er = st.number_input(f"ER – stint {j+1}", min_value=0, step=1, key=f"er_{i}_{j}")
                h = st.number_input(f"H – stint {j+1}", min_value=0, step=1, key=f"h_{i}_{j}")
                bb = st.number_input(f"BB – stint {j+1}", min_value=0, step=1, key=f"bb_{i}_{j}")
                k = st.number_input(f"K – stint {j+1}", min_value=0, step=1, key=f"k_{i}_{j}")
                sb = st.number_input(f"SB – stint {j+1}", min_value=0, step=1, key=f"sb_{i}_{j}")
                cs = st.number_input(f"CS – stint {j+1}", min_value=0, step=1, key=f"cs_{i}_{j}")
                big = st.checkbox(f"Big inning (≥3 ER) – stint {j+1}", key=f"big_{i}_{j}")

                stints.append({
                    "catcher_id": catcher_id,
                    "outs": ip_to_outs(ip_val),
                    "er": er,
                    "h": h,
                    "bb": bb,
                    "k": k,
                    "sb": sb,
                    "cs": cs,
                    "big_inning": big,
                })

            pitchers_data.append({
                "pitcher_id": pitcher_id,
                "stints": stints,
            })

        submitted = st.form_submit_button("Save Game")

        if submitted:
            if not opponent:
                st.error("Opponent is required.")
                return

            game_res = supabase.table("games").insert({
                "team_id": team_id,
                "game_number": int(game_number),
                "date": str(game_date),
                "opponent": opponent,
            }).execute()
            game_id = game_res.data[0]["id"]

            for p in pitchers_data:
                total_outs = sum(s["outs"] for s in p["stints"])
                total_er = sum(s["er"] for s in p["stints"])
                total_h = sum(s["h"] for s in p["stints"])
                total_bb = sum(s["bb"] for s in p["stints"])
                total_k = sum(s["k"] for s in p["stints"])
                total_sb = sum(s["sb"] for s in p["stints"])
                total_cs = sum(s["cs"] for s in p["stints"])

                app_res = supabase.table("pitcher_appearances").insert({
                    "game_id": game_id,
                    "pitcher_id": p["pitcher_id"],
                    "total_outs": total_outs,
                    "total_er": total_er,
                    "total_h": total_h,
                    "total_bb": total_bb,
                    "total_k": total_k,
                    "total_sb": total_sb,
                    "total_cs": total_cs,
                }).execute()
                appearance_id = app_res.data[0]["id"]

                for s in p["stints"]:
                    supabase.table("catcher_stints").insert({
                        "appearance_id": appearance_id,
                        "catcher_id": s["catcher_id"],
                        "outs": s["outs"],
                        "er": s["er"],
                        "h": s["h"],
                        "bb": s["bb"],
                        "k": s["k"],
                        "sb": s["sb"],
                        "cs": s["cs"],
                        "big_inning": s["big_inning"],
                    }).execute()

            st.success("Game saved.")

if __name__ == "__main__":
    main()