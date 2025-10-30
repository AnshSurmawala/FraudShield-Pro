import streamlit as st

st.set_page_config(
    page_title="Test App",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Test App")
st.write("This is a test to see if Streamlit is working correctly.")

st.sidebar.title("Test Sidebar")
st.sidebar.write("Sidebar is working!")

if st.button("Test Button"):
    st.success("Button clicked successfully!")

st.write("App is running correctly!")