"""Execute the packaged commercial SQL against disposable PostgreSQL tables.

Use a local PostgreSQL installation with initdb, pg_ctl and psql on PATH.
Only the temporary directory's private Unix socket accepts connections.
"""
import os
import re
import subprocess
import tempfile
from pathlib import Path

GUIDE = Path(__file__).resolve().parents[2] / "plugins/kismet-operators/skills/kismet-generate-demand/references/commercial-glimpses.md"
BRAND = "00000000-0000-4000-8000-000000000001"
HOME = "00000000-0000-4000-8000-000000000002"
NEW = "00000000-0000-4000-8000-000000000003"


def check(database):
    pickup, = re.findall(r"```sql\n(.*?)\n```", GUIDE.read_text(), re.S)
    # Two stays overlap at the same home. The new home has no qualifying history.
    database(f"""
      CREATE TABLE mgr_insight_v_vacation_rentals(id uuid, vacation_rental_slug text,collection_id uuid);
      CREATE TABLE mgr_insight_v_vr_reservations(vacation_rental_id uuid, check_in date, check_out date, booked_at timestamptz,
        status text default 'confirmed', cancelled_at timestamptz, is_owner_stay boolean default false);
      INSERT INTO mgr_insight_v_vacation_rentals VALUES ('{HOME}','old','{BRAND}'),('{NEW}','new','{BRAND}');
      INSERT INTO mgr_insight_v_vr_reservations(vacation_rental_id,check_in,check_out,booked_at)
        VALUES ('{HOME}','2025-05-01','2025-05-04','2025-01-01'),
        ('{HOME}',date '2027-01-11'-364,date '2027-01-11'-361,'2026-01-01'),
        ('{HOME}',date '2027-01-11'-364,date '2027-01-11'-362,'2026-01-02'),
        ('{NEW}',date '2027-01-11'-364,date '2027-01-11'-363,'2026-01-01');
    """)
    def select(query, types, args):
        # All fixture parameters are constants. The shipped query uses binds.
        output = database(f"PREPARE q({types}) AS {query}; EXECUTE q({args});", csv=True)
        import csv as csv_reader
        return list(csv_reader.DictReader(output.splitlines()))
    args = f"'{BRAND}', ARRAY['{HOME}','{NEW}']::uuid[], '2027-01-11', '2026-12-01T19:00Z', ARRAY[4,6]"
    rows = select(pickup, "uuid,uuid[],date,timestamptz,int[]", args)
    by_shift = {r["label"]: r for r in rows if r["section"] == "scenario"}
    assert set(by_shift) == {"357","364","371"}
    assert all(r["all_open"]=="10" and r["comparable_open"]=="4" for r in by_shift.values())
    assert [by_shift[k]["residual"] for k in ("357","364","371")] == ["4","1","4"]
    capped = select(pickup, "uuid,uuid[],date,timestamptz,int[]", args.replace("ARRAY[4,6]", "ARRAY[2,6]"))
    assert next(r for r in capped if r["label"] == "364")["absorbable"] == "2"
    database(f"UPDATE mgr_insight_v_vr_reservations SET booked_at=NULL WHERE check_in=date '2027-01-11'-364 AND vacation_rental_id='{HOME}'")
    assert all(r["comparable_open"]=="0" for r in select(pickup,"uuid,uuid[],date,timestamptz,int[]",
      f"'{BRAND}',ARRAY['{HOME}']::uuid[],'2027-01-11','2026-12-01T19:00Z',ARRAY[2]") if r["section"]=="scenario")


def main(check_queries=check):
    with tempfile.TemporaryDirectory(prefix="commercial-pg-",dir="/tmp") as folder:
        data = str(Path(folder)/"data")
        subprocess.run(["initdb","-D",data,"--no-locale","-A","trust"],check=True,stdout=subprocess.DEVNULL)
        subprocess.run(["pg_ctl","-D",data,"-l",str(Path(folder)/"postgres.log"),"-o",
                        f"-c listen_addresses='' -c unix_socket_directories={folder}","-w","start"],check=True,stdout=subprocess.DEVNULL)
        try:
            def database(sql, csv=False):
                cmd = ["psql","-X","-q","-h",folder,"-d","postgres","-v","ON_ERROR_STOP=1"]
                if csv:
                    cmd.append("--csv")
                return subprocess.run(cmd,input=sql,text=True,check=True,capture_output=False,
                                      stdout=subprocess.PIPE,env={**os.environ,"PGOPTIONS":"-c timezone=UTC"}).stdout
            check_queries(database)
        finally:
            subprocess.run(["pg_ctl","-D",data,"-m","fast","-w","stop"],check=True,stdout=subprocess.DEVNULL)
    print("Commercial SQL checks passed.")


if __name__ == "__main__":
    main()
