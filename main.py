import sys
from PyQt5.QtWidgets import QApplication
from database import initialize_db
from ui.login import LoginWindow

def main():
    # Database initialize karo
    initialize_db()
    
    # App start karo
    app = QApplication(sys.argv)
    app.setApplicationName("Wood Shop Manager")
    
    # Login window show karo
    window = LoginWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()