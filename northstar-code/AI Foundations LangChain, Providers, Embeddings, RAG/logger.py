class Logger:
    RESET = "\033[0m"

    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"

    @classmethod
    def section(cls, title: str):
        print(f"\n{cls.BLUE}{'=' * 60}")
        print(title)
        print(f"{'=' * 60}{cls.RESET}")

    @classmethod
    def info(cls, message):
        print(f"{cls.CYAN}{message}{cls.RESET}")

    @classmethod
    def success(cls, message):
        print(f"{cls.GREEN}{message}{cls.RESET}")

    @classmethod
    def warning(cls, message):
        print(f"{cls.YELLOW}{message}{cls.RESET}")