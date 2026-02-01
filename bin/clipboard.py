
import subprocess
def copy(text):
    try:
        p = subprocess.Popen(['termux-clipboard-set'], stdin=subprocess.PIPE)
        p.communicate(input=text.encode('utf-8'))
        return True
    except: return False
