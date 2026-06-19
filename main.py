# main.py
# Entry point of the application: starts the Telegram bot.

from bot import create_application


def main():
    application = create_application()
    application.run_polling()


if __name__ == "__main__":
    main()
