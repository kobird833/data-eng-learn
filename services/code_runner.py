import duckdb
import subprocess
import tempfile
import os
import html


def run_sql(code, datasets_dir, dataset_file=None, timeout=10, setup_code=None):
    """Execute SQL using DuckDB and return (success, output)."""
    try:
        con = duckdb.connect(":memory:")

        # Load dataset if specified
        if dataset_file and datasets_dir:
            filepath = os.path.join(datasets_dir, dataset_file)
            if os.path.exists(filepath):
                table_name = os.path.splitext(dataset_file)[0]
                if dataset_file.endswith(".csv"):
                    con.execute(f"CREATE TABLE {table_name} AS SELECT * FROM read_csv_auto('{filepath.replace(chr(92), '/')}')")
                elif dataset_file.endswith(".parquet"):
                    con.execute(f"CREATE TABLE {table_name} AS SELECT * FROM read_parquet('{filepath.replace(chr(92), '/')}')")

        # Run setup code first (for test queries that build on student code)
        if setup_code:
            con.execute(setup_code)

        result = con.execute(code)
        rows = result.fetchall()
        columns = [desc[0] for desc in result.description] if result.description else []

        if not columns:
            return True, "Query executed successfully (no output)."

        # Format as table
        output_lines = ["\t".join(str(c) for c in columns)]
        for row in rows[:200]:  # Limit rows
            output_lines.append("\t".join(str(v) for v in row))

        if len(rows) > 200:
            output_lines.append(f"... ({len(rows)} total rows, showing first 200)")

        output = "\n".join(output_lines)
        con.close()
        return True, html.escape(output)

    except Exception as e:
        return False, html.escape(str(e))


def run_python(code, timeout=10):
    """Execute Python code in a subprocess and return (success, output)."""
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(code)
            f.flush()
            tmp_path = f.name

        result = subprocess.run(
            ["python", tmp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=tempfile.gettempdir(),
        )
        os.unlink(tmp_path)

        if result.returncode == 0:
            output = result.stdout if result.stdout else "Code executed successfully (no output)."
            return True, html.escape(output)
        else:
            error = result.stderr if result.stderr else "Unknown error"
            return False, html.escape(error)

    except subprocess.TimeoutExpired:
        os.unlink(tmp_path)
        return False, f"Code timed out after {timeout} seconds."
    except Exception as e:
        return False, html.escape(str(e))
