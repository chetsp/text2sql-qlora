"""Optional read-only Hopper checks for the 11 annotations needing stored values.
Run from the research checkout: python scripts/check_annotation_values.py --db-root data/spider_data/database --output annotation-value-checks.json
This collects evidence only; it does not automatically confirm semantic labels.
"""
import argparse,json,sqlite3,time
from pathlib import Path
checks={
'dev-214':('flight_2',["SELECT Airline, Abbreviation FROM airlines WHERE lower(Airline) LIKE '%jetblue%' OR lower(Abbreviation) LIKE '%jetblue%' LIMIT 20"]),
'dev-448':('wta_1',["SELECT DISTINCT winner_name FROM matches WHERE year IN (2013,2016) LIMIT 20","SELECT first_name,last_name FROM players LIMIT 20"]),
'dev-114':('car_1',["SELECT CountryId,CountryName FROM countries WHERE lower(CountryName)='france' LIMIT 20","SELECT Country,typeof(Country) FROM car_makers LIMIT 20"]),
'dev-767':('world_1',["SELECT DISTINCT Language,IsOfficial FROM countrylanguage WHERE lower(Language)='english' LIMIT 20"]),
'dev-957':('dog_kennels',["SELECT DISTINCT state FROM Owners WHERE lower(state) IN ('virginia','va') LIMIT 20"]),
'dev-361':('cre_Doc_Template_Mgt',["SELECT paragraph_text,quote(paragraph_text),paragraph_text LIKE 'korea',paragraph_text='Korea ' FROM Paragraphs WHERE lower(paragraph_text) LIKE '%korea%' LIMIT 20"]),
'dev-387':('course_teach',["SELECT Name,Hometown,quote(Hometown),Hometown!='little lever urban district',Hometown!='Little Lever Urban District' FROM teacher LIMIT 30"]),
'dev-578':('student_transcripts_tracking',["SELECT COUNT(DISTINCT current_address_id),COUNT(DISTINCT permanent_address_id) FROM Students","SELECT current_address_id,permanent_address_id FROM Students LIMIT 20"]),
'dev-362':('cre_Doc_Template_Mgt',["SELECT paragraph_text,other_details,quote(paragraph_text),paragraph_text LIKE 'korea',paragraph_text LIKE '%Korea%' FROM Paragraphs WHERE lower(paragraph_text) LIKE '%korea%' LIMIT 20"]),
'dev-756':('world_1',["SELECT cl.Language,COUNT(*) FROM country AS c JOIN countrylanguage AS cl ON c.Code=cl.CountryCode WHERE c.Continent='Asia' GROUP BY cl.Language ORDER BY COUNT(*) DESC LIMIT 10","SELECT cl.Language,cl.Percentage,c.Name FROM country AS c JOIN countrylanguage AS cl ON c.Code=cl.CountryCode WHERE c.Continent='Asia' ORDER BY cl.Percentage DESC LIMIT 10"]),
'dev-287':('employee_hire_evaluation',["SELECT Name,COUNT(*) FROM shop GROUP BY Name HAVING COUNT(*)>1","SELECT COUNT(*),s.Name FROM hiring h JOIN shop s ON h.Shop_ID=s.Shop_ID GROUP BY s.Name","SELECT s.Name,COUNT(*) FROM hiring h JOIN shop s ON h.Shop_ID=s.Shop_ID GROUP BY h.Shop_ID"])
}
p=argparse.ArgumentParser();p.add_argument('--db-root',required=True);p.add_argument('--output',required=True);args=p.parse_args();out=Path(args.output)
if out.exists():raise ValueError('Output exists; preserve prior evidence')
root=Path(args.db_root).resolve();result={}
for key,(db,queries) in checks.items():
 path=root/db/(db+'.sqlite');assert path.is_relative_to(root)
 records=[]
 try:
  conn=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True);conn.execute('PRAGMA query_only=ON')
  try:
   for query in queries:
    start=time.monotonic();conn.set_progress_handler(lambda:int(time.monotonic()-start>10),1000)
    try:
     cur=conn.execute(query);rows=cur.fetchmany(51);records.append(dict(query=query,columns=[x[0] for x in cur.description],rows=rows[:50],truncated=len(rows)>50))
    except Exception as e:records.append(dict(query=query,error=str(e)))
  finally:conn.close()
 except Exception as e:records.append(dict(database_error=str(e)))
 result[key]=dict(database=db,checks=records)
out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print('Saved evidence for',len(result),'cases to',out)
