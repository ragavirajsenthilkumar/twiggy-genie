import requests
import streamlit as st

from streamlit_geolocation import streamlit_geolocation
from dotenv import load_dotenv

from app.agent.gemini_agent import chat_with_gemini


# =====================================================
# CONFIGURATION
# =====================================================

load_dotenv()

API_URL = "http://127.0.0.1:8000"

DIET_OPTIONS = [
    "veg",
    "nonveg",
    "jain",
    "eggetarian"
]

st.set_page_config(
    page_title="Twiggy Genie",
    page_icon="🍽️",
    layout="wide"
)


# =====================================================
# SESSION STATE
# =====================================================

DEFAULT_SESSION_STATE = {
    "token": None,
    "user_id": None,
    "profile": None,
    "conversation_history": None,
    "messages": [],
    "tool_calls": [],
    "flash_message": None,

    # Physical GPS coordinates
    "signup_latitude": "",
    "signup_longitude": "",
    "eval_latitude": "",
    "eval_longitude": "",
    "profile_latitude": "",
    "profile_longitude": "",

    # Delivery destination coordinates
    "signup_delivery_latitude": "",
    "signup_delivery_longitude": "",
    "profile_delivery_latitude": "",
    "profile_delivery_longitude": "",

    # Location signatures
    "signup_location_signature": None,
    "eval_location_signature": None,
    "profile_location_signature": None
}

for key, value in DEFAULT_SESSION_STATE.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# SESSION HELPERS
# =====================================================

def clear_session():

    st.session_state.token = None
    st.session_state.user_id = None
    st.session_state.profile = None

    st.session_state.conversation_history = None
    st.session_state.messages = []
    st.session_state.tool_calls = []

    st.session_state.flash_message = (
        "Logged out successfully."
    )

    st.session_state.profile_location_signature = None


def activate_session(auth_data):

    token = auth_data.get("token")

    if not token:
        raise ValueError(
            "Authentication response did not contain a token."
        )

    response = requests.get(
        f"{API_URL}/api/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=15
    )

    response.raise_for_status()

    profile = response.json()

    st.session_state.token = token
    st.session_state.user_id = profile["user_id"]
    st.session_state.profile = profile

    st.session_state.conversation_history = None
    st.session_state.messages = []
    st.session_state.tool_calls = []

    # Restore physical GPS coordinates
    st.session_state.profile_latitude = (
        coordinate_value(profile.get("latitude"))
    )

    st.session_state.profile_longitude = (
        coordinate_value(profile.get("longitude"))
    )

    # Restore delivery destination coordinates
    st.session_state.profile_delivery_latitude = (
        coordinate_value(profile.get("delivery_latitude"))
    )

    st.session_state.profile_delivery_longitude = (
        coordinate_value(profile.get("delivery_longitude"))
    )

    st.session_state.profile_location_signature = None


# =====================================================
# API HELPERS
# =====================================================

def get_headers():

    return {
        "Authorization": f"Bearer {st.session_state.token}",
        "Content-Type": "application/json"
    }


# =====================================================
# REGISTER USER
# =====================================================

def register_user(
    name,
    email,
    password,
    address,
    diet,
    allergens,
    city,
    budget,
    latitude,
    longitude,
    delivery_latitude,
    delivery_longitude
):

    response = requests.post(
        f"{API_URL}/api/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "address": address,
            "diet": diet,
            "allergens": allergens,
            "city": city,
            "budget": budget,

            # Physical GPS
            "latitude": latitude,
            "longitude": longitude,

            # Delivery destination
            "delivery_latitude": delivery_latitude,
            "delivery_longitude": delivery_longitude
        },
        timeout=15
    )

    if not response.ok:

        try:
            detail = response.json().get(
                "detail",
                response.text
            )

        except ValueError:
            detail = response.text

        raise ValueError(
            f"Registration API error "
            f"({response.status_code}): {detail}"
        )

    return response.json()


# =====================================================
# LOGIN USER
# =====================================================

def login_user(email, password):

    response = requests.post(
        f"{API_URL}/api/auth/login",
        json={
            "email": email,
            "password": password
        },
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# EVALUATION USER
# =====================================================

def create_evaluation_user(
    diet,
    allergens,
    city,
    budget,
    latitude,
    longitude
):

    response = requests.post(
        f"{API_URL}/api/eval/token",
        json={
            "diet": diet,
            "allergens": allergens,
            "city": city,
            "budget": budget,
            "latitude": latitude,
            "longitude": longitude
        },
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# GET USER
# =====================================================

def get_user():

    response = requests.get(
        f"{API_URL}/api/me",
        headers=get_headers(),
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# UPDATE USER PROFILE
# =====================================================

def update_user_profile(profile_data):

    response = requests.put(
        f"{API_URL}/api/me",
        headers=get_headers(),
        json=profile_data,
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# GET CART
# =====================================================

def get_cart():

    if (
        not st.session_state.token
        or not st.session_state.user_id
    ):
        return None

    response = requests.get(
        f"{API_URL}/api/cart/{st.session_state.user_id}",
        headers=get_headers(),
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# =====================================================
# ALLERGEN PARSER
# =====================================================

def parse_allergens(allergen_text):

    return [
        item.strip()
        for item in allergen_text.split(",")
        if item.strip()
    ]


# =====================================================
# COORDINATE HELPERS
# =====================================================

def coordinate_value(value):

    if value is None:
        return ""

    return str(value)


def parse_coordinates(latitude_text, longitude_text):

    latitude_text = str(latitude_text).strip()
    longitude_text = str(longitude_text).strip()

    if not latitude_text and not longitude_text:
        return None, None

    if not latitude_text or not longitude_text:

        raise ValueError(
            "Both latitude and longitude are required."
        )

    try:

        latitude = float(latitude_text)
        longitude = float(longitude_text)

    except (ValueError, TypeError):

        raise ValueError(
            "Latitude and longitude must be valid numbers."
        )

    if not -90 <= latitude <= 90:

        raise ValueError(
            "Latitude must be between -90 and 90."
        )

    if not -180 <= longitude <= 180:

        raise ValueError(
            "Longitude must be between -180 and 180."
        )

    return latitude, longitude


# =====================================================
# GEOLOCATION COMPONENT
# =====================================================

def detect_location(
    latitude_key,
    longitude_key,
    signature_key
):

    st.sidebar.markdown(
        "##### 📍 Detect My Current Location"
    )

    st.sidebar.caption(
        "Detects your physical GPS location, not your delivery address."
    )

    # Geolocation must remain outside Streamlit forms.
    with st.sidebar:

        location = streamlit_geolocation()

    if not isinstance(location, dict):
        return False

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if latitude is None or longitude is None:
        return False

    try:

        latitude = float(latitude)
        longitude = float(longitude)

    except (ValueError, TypeError):

        return False

    if not -90 <= latitude <= 90:
        return False

    if not -180 <= longitude <= 180:
        return False

    signature = (
        round(latitude, 7),
        round(longitude, 7)
    )

    # Update only the specified physical GPS fields.
    if st.session_state.get(signature_key) != signature:

        st.session_state[latitude_key] = str(latitude)

        st.session_state[longitude_key] = str(longitude)

        st.session_state[signature_key] = signature

        st.sidebar.success(
            "Physical GPS location detected successfully!"
        )

    return True


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("Twiggy Genie")

st.sidebar.markdown("### Account")


# =====================================================
# FLASH MESSAGE
# =====================================================

if st.session_state.flash_message:

    st.sidebar.success(
        st.session_state.flash_message
    )

    st.session_state.flash_message = None


# =====================================================
# LOGIN / REGISTRATION
# =====================================================

if not st.session_state.token:

    account_mode = st.sidebar.radio(
        "Choose an option",
        [
            "Login",
            "Sign Up",
            "Evaluation User"
        ]
    )

    # =================================================
    # LOGIN
    # =================================================

    if account_mode == "Login":

        with st.sidebar.form("login_form"):

            st.markdown("#### Login to Twiggy Genie")

            login_email = st.text_input("Email")

            login_password = st.text_input(
                "Password",
                type="password"
            )

            login_submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_submitted:

            try:

                auth_data = login_user(
                    login_email,
                    login_password
                )

                activate_session(auth_data)

                st.session_state.flash_message = (
                    "Login successful!"
                )

                st.rerun()

            except Exception as error:

                st.sidebar.error(
                    f"Login failed: {error}"
                )

    # =================================================
    # SIGN UP
    # =================================================

    elif account_mode == "Sign Up":

        # Physical GPS detector remains outside the form.
        detect_location(
            "signup_latitude",
            "signup_longitude",
            "signup_location_signature"
        )

        with st.sidebar.form("register_form"):

            st.markdown("#### Create Your Account")

            name = st.text_input("Full Name")

            email = st.text_input("Email")

            password = st.text_input(
                "Password",
                type="password"
            )

            address = st.text_input(
                "Delivery Address"
            )

            diet = st.selectbox(
                "Diet Preference",
                DIET_OPTIONS
            )

            allergen_text = st.text_input(
                "Allergens (comma separated)",
                placeholder="peanut, milk"
            )

            city = st.text_input(
                "City",
                value="Hyderabad"
            )

            # -----------------------------------------
            # PHYSICAL GPS
            # -----------------------------------------

            st.markdown("##### Your Current Physical Location")

            latitude_text = st.text_input(
                "Current GPS Latitude",
                key="signup_latitude",
                placeholder="Use Detect My Current Location"
            )

            longitude_text = st.text_input(
                "Current GPS Longitude",
                key="signup_longitude",
                placeholder="Use Detect My Current Location"
            )

            # -----------------------------------------
            # DELIVERY DESTINATION
            # -----------------------------------------

            st.markdown("##### Delivery Destination Coordinates")

            st.caption(
                "Enter coordinates for the delivery address above. "
                "These are separate from your current GPS location."
            )

            delivery_latitude_text = st.text_input(
                "Delivery Latitude",
                key="signup_delivery_latitude",
                placeholder="Enter delivery destination latitude"
            )

            delivery_longitude_text = st.text_input(
                "Delivery Longitude",
                key="signup_delivery_longitude",
                placeholder="Enter delivery destination longitude"
            )

            budget = st.number_input(
                "Default Budget (INR)",
                min_value=100,
                max_value=10000,
                value=500,
                step=100
            )

            register_submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_submitted:

            try:

                latitude, longitude = parse_coordinates(
                    latitude_text,
                    longitude_text
                )

                delivery_latitude, delivery_longitude = (
                    parse_coordinates(
                        delivery_latitude_text,
                        delivery_longitude_text
                    )
                )

                auth_data = register_user(
                    name,
                    email,
                    password,
                    address,
                    diet,
                    parse_allergens(allergen_text),
                    city,
                    budget,
                    latitude,
                    longitude,
                    delivery_latitude,
                    delivery_longitude
                )

                activate_session(auth_data)

                st.session_state.flash_message = (
                    "Account created successfully!"
                )

                st.rerun()

            except Exception as error:

                st.sidebar.error(
                    f"Registration failed: {error}"
                )

    # =================================================
    # EVALUATION USER
    # =================================================

    elif account_mode == "Evaluation User":

        st.sidebar.markdown(
            "#### Create / Reset Evaluation User"
        )

        detect_location(
            "eval_latitude",
            "eval_longitude",
            "eval_location_signature"
        )

        with st.sidebar.form("evaluation_form"):

            eval_diet = st.selectbox(
                "Diet",
                DIET_OPTIONS
            )

            eval_allergens = st.text_input(
                "Allergens",
                placeholder="peanut, milk"
            )

            eval_city = st.text_input(
                "City",
                value="Hyderabad"
            )

            st.markdown("##### Current Physical Location")

            eval_latitude_text = st.text_input(
                "Current GPS Latitude",
                key="eval_latitude",
                placeholder="Detect or enter manually"
            )

            eval_longitude_text = st.text_input(
                "Current GPS Longitude",
                key="eval_longitude",
                placeholder="Detect or enter manually"
            )

            eval_budget = st.number_input(
                "Budget (INR)",
                min_value=100,
                max_value=10000,
                value=500,
                step=100
            )

            eval_submitted = st.form_submit_button(
                "Create / Reset User",
                use_container_width=True
            )

        if eval_submitted:

            try:

                latitude, longitude = parse_coordinates(
                    eval_latitude_text,
                    eval_longitude_text
                )

                user_data = create_evaluation_user(
                    eval_diet,
                    parse_allergens(eval_allergens),
                    eval_city,
                    eval_budget,
                    latitude,
                    longitude
                )

                activate_session(user_data)

                st.session_state.flash_message = (
                    "Evaluation user created successfully!"
                )

                st.rerun()

            except Exception as error:

                st.sidebar.error(
                    f"User creation failed: {error}"
                )


# =====================================================
# AUTHENTICATED USER
# =====================================================

else:

    profile = st.session_state.profile or {}

    st.sidebar.success("Authenticated")

    st.sidebar.write(
        f"**Name:** {profile.get('name', 'User')}"
    )

    st.sidebar.caption(
        f"User ID: {st.session_state.user_id}"
    )

    st.sidebar.divider()

    # =================================================
    # PROFILE UPDATE
    # =================================================

    st.sidebar.markdown("### Your Profile")

    # =================================================
    # PHYSICAL GPS LOCATION
    # =================================================

    # IMPORTANT:
    # This component is outside the profile form.
    # It updates only physical GPS coordinates.
    # Delivery coordinates are never modified here.

    detect_location(
        "profile_latitude",
        "profile_longitude",
        "profile_location_signature"
    )

    current_diet = profile.get(
        "diet",
        "veg"
    )

    if current_diet not in DIET_OPTIONS:
        current_diet = "veg"

    with st.sidebar.form("profile_update_form"):

        updated_name = st.text_input(
            "Name",
            value=profile.get("name", "")
        )

        updated_address = st.text_input(
            "Delivery Address",
            value=profile.get("address", "")
        )

        updated_diet = st.selectbox(
            "Diet Preference",
            DIET_OPTIONS,
            index=DIET_OPTIONS.index(current_diet)
        )

        updated_allergens = st.text_input(
            "Allergens",
            value=", ".join(
                profile.get("allergens", [])
            )
        )

        updated_city = st.text_input(
            "City",
            value=profile.get("city", "Hyderabad")
        )

        # ---------------------------------------------
        # PHYSICAL GPS
        # ---------------------------------------------

        st.markdown("##### Your Current Physical Location")

        updated_latitude_text = st.text_input(
            "Current GPS Latitude",
            key="profile_latitude",
            placeholder="Detect or enter manually"
        )

        updated_longitude_text = st.text_input(
            "Current GPS Longitude",
            key="profile_longitude",
            placeholder="Detect or enter manually"
        )

        # ---------------------------------------------
        # DELIVERY DESTINATION
        # ---------------------------------------------

        st.markdown("##### Delivery Destination Coordinates")

        st.caption(
            "These coordinates must match your delivery address. "
            "Update them whenever your delivery destination changes."
        )

        updated_delivery_latitude_text = st.text_input(
            "Delivery Latitude",
            key="profile_delivery_latitude",
            placeholder="Enter delivery destination latitude"
        )

        updated_delivery_longitude_text = st.text_input(
            "Delivery Longitude",
            key="profile_delivery_longitude",
            placeholder="Enter delivery destination longitude"
        )

        updated_budget = st.number_input(
            "Default Budget (INR)",
            min_value=1.0,
            max_value=10000.0,
            value=float(
                profile.get("budget") or 500
            ),
            step=100.0
        )

        profile_submitted = st.form_submit_button(
            "Update Profile",
            use_container_width=True
        )

    if profile_submitted:

        try:

            latitude, longitude = parse_coordinates(
                updated_latitude_text,
                updated_longitude_text
            )

            delivery_latitude, delivery_longitude = (
                parse_coordinates(
                    updated_delivery_latitude_text,
                    updated_delivery_longitude_text
                )
            )

            updated_profile = update_user_profile({

                "name": updated_name,

                "address": updated_address,

                "diet": updated_diet,

                "allergens": parse_allergens(
                    updated_allergens
                ),

                "city": updated_city,

                "budget": updated_budget,

                # Physical GPS
                "latitude": latitude,

                "longitude": longitude,

                # Delivery destination
                "delivery_latitude": delivery_latitude,

                "delivery_longitude": delivery_longitude

            })

            st.session_state.profile = updated_profile

            st.session_state.flash_message = (
                "Profile updated successfully!"
            )

            st.rerun()

        except Exception as error:

            st.sidebar.error(
                f"Profile update failed: {error}"
            )

    # =================================================
    # LOGOUT
    # =================================================

    if st.sidebar.button(
        "Logout",
        use_container_width=True
    ):

        if st.session_state.token:

            try:

                requests.post(
                    f"{API_URL}/api/auth/logout",
                    headers=get_headers(),
                    timeout=15
                )

            except requests.RequestException:
                pass

        clear_session()

        st.rerun()


# =====================================================
# MAIN HEADER
# =====================================================

st.title("Twiggy Genie")

st.subheader(
    "Your AI-powered food ordering assistant"
)

st.write(
    "Discover restaurants, explore menus and order food "
    "using natural language."
)

st.divider()


# =====================================================
# MAIN LAYOUT
# =====================================================

chat_column, cart_column = st.columns([2, 1])


# =====================================================
# CHAT INTERFACE
# =====================================================

with chat_column:

    st.header("Chat with Genie")

    # DISPLAY CONVERSATION

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(
                message["content"]
            )

    # CHAT INPUT

    user_message = st.chat_input(
        "What would you like to eat?"
    )

    if user_message:

        if not st.session_state.token:

            st.warning(
                "Please log in or create an evaluation user first."
            )

        else:

            st.session_state.messages.append({

                "role": "user",

                "content": user_message

            })

            with st.chat_message("user"):

                st.markdown(user_message)

            with st.chat_message("assistant"):

                with st.spinner("Genie is thinking..."):

                    try:

                        result = chat_with_gemini(
                            message=user_message,
                            conversation_history=(
                                st.session_state.conversation_history
                            ),
                            token=st.session_state.token
                        )

                        answer = result["response"]

                        st.session_state.conversation_history = (
                            result["conversation_history"]
                        )

                        st.session_state.tool_calls = (
                            result["tool_calls"]
                        )

                        st.markdown(answer)

                        st.session_state.messages.append({

                            "role": "assistant",

                            "content": answer

                        })

                    except Exception as error:

                        st.error(
                            f"Something went wrong: {error}"
                        )

    # =================================================
    # MCP TOOL ACTIVITY
    # =================================================

    st.divider()

    st.subheader("MCP Tool Activity")

    if st.session_state.tool_calls:

        for index, tool in enumerate(
            st.session_state.tool_calls,
            start=1
        ):

            with st.expander(
                f"Tool Call {index}: "
                f"{tool.get('name', 'Unknown')}"
            ):

                st.json(
                    tool.get("arguments", tool)
                )

    else:

        st.info(
            "No MCP tool calls yet."
        )


# =====================================================
# LIVE CART
# =====================================================

with cart_column:

    st.header("Your Cart")

    if st.button(
        "Refresh Cart",
        use_container_width=True
    ):

        st.rerun()

    if st.session_state.token:

        try:

            cart = get_cart()

            if cart:

                items = cart.get(
                    "items",
                    []
                )

                if items:

                    for item in items:

                        st.markdown(
                            f"**{item.get('name', 'Dish')}**"
                        )

                        st.write(
                            f"Quantity: {item.get('quantity', 1)}"
                        )

                        st.write(
                            f"Price: INR {item.get('price', 0)}"
                        )

                        st.divider()

                    st.subheader(
                        f"Total: INR {cart.get('total', 0)}"
                    )

                else:

                    st.info(
                        "Your cart is empty."
                    )

            else:

                st.info(
                    "Your cart is empty."
                )

        except Exception as error:

            st.error(
                f"Unable to load cart: {error}"
            )

    else:

        st.info(
            "Log in to view your cart."
        )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Twiggy Genie | Powered by Gemini, MCP and FastAPI"
)