import json
import os
import subprocess
import sys
from collections import Counter

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

from coverage import coverage, groups, clusters, dedup_templates, raw_templates  # noqa: E402
from soft_template import soft_template, ParseFailure  # noqa: E402


def test_paper_worked_example():
    sql = ("SELECT c.name FROM customers AS c JOIN orders AS o ON c.id = o.customer_id "
           "WHERE o.amount > 100 ORDER BY o.amount DESC LIMIT 10")
    assert soft_template(sql) == ("SELECT variable FROM variable AS variable JOIN variable AS variable "
                                  "ON variable = variable WHERE variable > num ORDER BY variable DESC LIMIT num")


def test_double_quoted_values_are_strings():
    assert soft_template('SELECT name FROM people WHERE status = "active"') == \
        "SELECT variable FROM variable WHERE variable = string"


def test_literal_types():
    assert soft_template("SELECT a FROM t WHERE d = '2020-01-02' AND x IS NULL") == \
        "SELECT variable FROM variable WHERE variable = date AND variable IS others"


def test_count_star_kept():
    assert soft_template("SELECT count(*) FROM singer") == "SELECT COUNT(*) FROM variable"


def test_canonical_merges_operand_order_and_alias():
    a = soft_template("SELECT a FROM t AS x WHERE b = 1 AND c = 'q'", ("drop_alias", "sort_ops"))
    b = soft_template("SELECT a FROM t WHERE c = 'q' AND b = 1", ("drop_alias", "sort_ops"))
    assert a == b
    assert soft_template("SELECT a FROM t AS x WHERE b = 1") != soft_template("SELECT a FROM t WHERE b = 1")


def test_parse_failure_raises():
    with pytest.raises(ParseFailure):
        soft_template("SELECT FROM WHERE (")


def test_coverage_counts():
    c = Counter({"a": 6, "b": 2, "c": 1, "d": 1})
    cov = coverage(c)
    assert cov[50]["templates"] == 1
    assert cov[70]["templates"] == 2
    assert cov[100]["templates"] == 4
    assert groups(c) == {"high_100plus": 0, "middle_10_99": 0, "tail_2_9": 2, "once": 2}


def test_dedup_counts_each_sql_once():
    rows = [{"db_id": "x", "query": "SELECT a FROM t"}, {"db_id": "x", "query": "select a  from t"},
            {"db_id": "y", "query": "SELECT a FROM t"}]
    cl = clusters(rows, ["T", "T", "T"])
    assert len(dedup_templates(cl)) == 2
    assert len(raw_templates(cl)) == 3


def test_primary_runner_refuses_without_valid_seal(tmp_path):
    out = tmp_path / "primary"
    out.mkdir()
    (out / "primary.json").write_text("{}")
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_primary.py"), str(out)],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert "seal" in proc.stderr or "refusing" in proc.stderr
    assert json.loads((out / "primary.json").read_text()) == {}
