"""Execute the packaged commercial SQL against disposable PostgreSQL tables.

Use a local PostgreSQL installation with initdb, pg_ctl and psql on PATH.
Only the temporary directory's private Unix socket accepts connections.
"""
import json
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
    pickup, fees = re.findall(r"```sql\n(.*?)\n```", GUIDE.read_text(), re.S)
    # Rows intentionally share nights and include canceled, owner and unknown fee records.
    database(f"""
      CREATE TABLE mgr_insight_v_vacation_rentals(id uuid, vacation_rental_slug text,collection_id uuid);
      CREATE TABLE mgr_insight_v_vr_reservations(vacation_rental_id uuid, check_in date, check_out date, booked_at timestamptz,
        status text default 'confirmed', cancelled_at timestamptz, is_owner_stay boolean default false,
        channel text, currency text, nights_count int, channel_commission_cents bigint);
      INSERT INTO mgr_insight_v_vacation_rentals VALUES ('{HOME}','old','{BRAND}'),('{NEW}','new','{BRAND}');
      INSERT INTO mgr_insight_v_vr_reservations(vacation_rental_id,check_in,check_out,booked_at)
        VALUES ('{HOME}','2025-05-01','2025-05-04','2025-01-01'),
        ('{HOME}',date '2027-01-11'-364,date '2027-01-11'-361,'2026-01-01'),
        ('{HOME}',date '2027-01-11'-364,date '2027-01-11'-362,'2026-01-02'),
        ('{NEW}',date '2027-01-11'-364,date '2027-01-11'-363,'2026-01-01');
      INSERT INTO mgr_insight_v_vr_reservations(vacation_rental_id,check_in,check_out,booked_at,channel,currency,nights_count,channel_commission_cents)
        SELECT '{HOME}', date '2026-10-01'+n,date '2026-10-03'+n,'2026-09-01',
          CASE WHEN n<5 THEN 'AIRBNB' ELSE 'DIRECT' END, 'USD',2,
          CASE WHEN n=4 THEN NULL WHEN n<4 THEN 9000 ELSE 1000 END FROM generate_series(1,7) n;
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
    args = f"'{BRAND}','2026-10-01','2026-11-01'"
    row, = select(fees, "uuid,date,date", args)
    assert (row["ota_stays"], row["ota_known"], row["matched_ota_stays"], row["fee_difference_per_matched_ota_stay_cents"]) == ("4","3","3","8000")
    database(f"UPDATE mgr_insight_v_vr_reservations SET is_owner_stay=true WHERE channel='DIRECT' AND check_in='2026-10-08'")
    row, = select(fees, "uuid,date,date", args)
    assert (row["matched_ota_stays"],row["fee_difference_per_matched_ota_stay_cents"]) == ("0","")
    database(f"""
      INSERT INTO mgr_insight_v_vr_reservations(vacation_rental_id,check_in,check_out,booked_at,channel,currency,nights_count,channel_commission_cents)
        SELECT '{NEW}', date '2026-10-01'+n,date '2026-10-03'+n,'2026-09-01',
          CASE WHEN n<=6 THEN 'VRBO' ELSE 'DIRECT' END,'USD',2,
          CASE WHEN n<=6 THEN 3000 ELSE 1500 END FROM generate_series(1,9) n;
      UPDATE mgr_insight_v_vr_reservations SET is_owner_stay=false WHERE channel='DIRECT';
    """)
    row, = select(fees, "uuid,date,date", args)
    assert (row["matched_ota_stays"], row["matched_strata"], row["fee_difference_per_matched_ota_stay_cents"]) == ("9","2","3667")
    database(f"UPDATE mgr_insight_v_vr_reservations SET booked_at=NULL WHERE check_in=date '2027-01-11'-364 AND vacation_rental_id='{HOME}'")
    assert all(r["comparable_open"]=="0" for r in select(pickup,"uuid,uuid[],date,timestamptz,int[]",
      f"'{BRAND}',ARRAY['{HOME}']::uuid[],'2027-01-11','2026-12-01T19:00Z',ARRAY[2]") if r["section"]=="scenario")


def main():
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
            check(database)
        finally:
            subprocess.run(["pg_ctl","-D",data,"-m","fast","-w","stop"],check=True,stdout=subprocess.DEVNULL)
    print("Commercial SQL checks passed.")


if __name__ == "__main__":
    main()
