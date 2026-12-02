"""Run the shipped weekly shopping queries against disposable PostgreSQL fixtures."""
import csv
import re
from commercial_sql_test import BRAND, GUIDE, main

def check_shopping(database):
    shop, needs = re.findall(r"```sql\n(.*?)\n```", GUIDE.with_name("weekly-shopping.md").read_text(), re.S)
    database(f"""
      CREATE TABLE mgr_insight_v_content_events(id serial,client_session_id text,vacation_rental_slug text,
        timestamp timestamptz,action_type text,stay_check_in text default '2027-01-11',stay_check_out text default '2027-01-13',
        guest_count integer default 2,stay_total_cents int,stay_currency text default 'USD',utm_medium text,
        collection_slug text default 'cedar',environment text default 'production',is_bot boolean default false,
        classification text,tracking_mode text default 'client');
      CREATE TABLE mgr_insight_v_vacation_rentals(id integer,collection_id uuid,vacation_rental_slug text);
      INSERT INTO mgr_insight_v_vacation_rentals VALUES(1,'{BRAND}','cedar'),(2,'{BRAND}','fir'),(3,NULL,'elsewhere');
      CREATE TABLE mgr_insight_v_vr_reservations(id serial,kid_sid text,check_in date default '2027-01-11',
        check_out date default '2027-01-13',guests_count int default 2,vacation_rental_id int,
        booked_at timestamptz,status text default 'confirmed',is_owner_stay boolean default false,cancelled_at timestamptz);
      INSERT INTO mgr_insight_v_content_events(client_session_id,vacation_rental_slug,timestamp,action_type,stay_total_cents) VALUES
        ('a','cedar','2026-11-19','property_view',NULL),('a','cedar','2026-11-19 10:00','property_view',40000),
        ('a','fir','2026-11-20','property_view',35000),('a','fir','2026-11-24','property_view',10000),
        ('b','cedar','2026-11-19','property_view',40000),('b','cedar','2026-11-20','begin_checkout',40000),
        ('c','cedar','2026-11-19','property_view',40000),('d','cedar','2026-11-19','property_view',40000),
        ('d','fir','2026-11-20','property_view',1000),(NULL,'fir','2026-11-20','property_view',35000),
        ('not-mature','cedar','2026-11-28','property_view',40000),('a','cedar','2026-11-12','property_view',40000);
      UPDATE mgr_insight_v_content_events SET stay_currency='EUR' WHERE client_session_id='d' AND vacation_rental_slug='fir';
      INSERT INTO mgr_insight_v_vr_reservations(kid_sid,vacation_rental_id,booked_at) VALUES
        ('a',1,'2026-11-18'),('a',2,'2026-11-21'),('a',1,'2026-11-22'),('b',3,'2026-11-20'),('b',1,'2026-11-29'),('c',1,'2026-11-20'),('d',2,'2026-11-22');
      INSERT INTO mgr_insight_v_vr_reservations(kid_sid,vacation_rental_id,booked_at,guests_count) VALUES('b',1,'2026-11-20',4);
      INSERT INTO mgr_insight_v_vr_reservations(kid_sid,vacation_rental_id,booked_at,status) VALUES('b',1,'2026-11-20','cancelled');

      CREATE TABLE mgr_insight_v_current_searches(ask_id int,collection_id int,matched_count int);
      CREATE TABLE mgr_insight_v_current_search_date_options(ask_id int,collection_id int,collection_slug text,environment text,
        option_count int,guests int,check_in date,check_out date,asked_at timestamptz);
      CREATE TABLE mgr_insight_v_guest_ask_facets(ask_id int,collection_slug text,kind text,strength text,value text);
      INSERT INTO mgr_insight_v_current_searches VALUES(1,1,0),(2,1,0),(3,1,NULL);
      INSERT INTO mgr_insight_v_current_search_date_options VALUES(1,1,'cedar','production',1,6,'2027-01-11','2027-01-13','2026-11-19'),
        (2,1,'cedar','production',2,6,'2027-01-11','2027-01-13','2026-11-19'),(3,1,'cedar','production',1,2,'2027-01-12','2027-01-15','2026-11-19');
      INSERT INTO mgr_insight_v_guest_ask_facets VALUES(1,'cedar','place',NULL,'Coast'),(1,'cedar','want','required','pets'),(1,'cedar','want','preferred','pool');
    """)
    def rows(query, types, args):
        return list(csv.DictReader(database(f"PREPARE q({types}) AS {query}; EXECUTE q({args});", csv=True).splitlines()))
    params=f"'cedar','{BRAND}','2027-01-11','2026-12-02T00:00:00Z'"
    results=rows(shop,"text,uuid,date,timestamptz",params)
    total=next(x for x in results if x['period']=='current' and x['section']=='all')
    assert [int(total[k]) for k in ('sessions','same_home','other_home','unlinked','cheaper_other','checkout_unlinked','priced_booked')]==[4,1,2,1,1,1,3],total
    assert total['confirmed_collection_bookings']=='3'
    assert total['booking_outcome_statement']=='Our collection confirmed 3 bookings. 1 booked the first home. 2 booked another of our homes. For 1 session-stay the outcome is unknown. Missing receipts cannot establish a lost booking.'
    brief=rows("SELECT booking_outcome_statement FROM ("+shop+") AS weekly WHERE period='current' AND section='all'","text,uuid,date,timestamptz",params)
    assert brief==[{'booking_outcome_statement':total['booking_outcome_statement']}]
    assert [int(total[k]) for k in ('dated_views','eligible_views')]==[9,8],total
    assert any(x['section']=='alternative' and 'cedar to fir' in x['label'] for x in results)
    assert next(x for x in results if x['period']=='prior' and x['section']=='all')['sessions']=='1'
    wants=rows(needs,"text,date,timestamptz","'cedar','2027-01-11','2026-12-02T00:00:00Z'")
    assert len(wants)==2 and wants[0]['destination']=='Coast' and wants[0]['requirements']=='pets'
    assert wants[0]['zero_matches']=='1' and wants[1]['unknown_matches']=='1'
    empty=rows(shop,"text,uuid,date,timestamptz",params.replace("'cedar'","'other'"))
    assert empty[0]['booking_outcome_statement']=='No eligible session-stays were observed. Actual booking outcomes are unknown.'
    assert len(empty)==1 and empty[0]['sessions']=='0' and empty[0]['dated_views']=='0'

if __name__ == "__main__":
    main(check_shopping)
