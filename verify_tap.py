import sys
print(f"Python executable: {sys.executable}")
try:
    import tapsdk
    print(f"TAP SDK imported successfully from {tapsdk.__file__}")
    from tapsdk import TapSDK, TapInputMode
    from tapsdk.models import InputMode
    print("TapSDK, TapInputMode, InputMode imported")
except Exception as e:
    print(f"FAILED to import tapsdk: {e}")
    import traceback
    traceback.print_exc()
