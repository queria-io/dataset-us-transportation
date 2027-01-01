from dbt.cli.main import dbtRunner

from prepare import validate

if __name__ == "__main__":
    validate()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbtRunner().invoke(command).success:
            raise SystemExit(1)
