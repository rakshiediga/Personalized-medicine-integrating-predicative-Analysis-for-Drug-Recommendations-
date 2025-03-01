
LOAD DATA LOCAL INFILE 'D:/medicine.csv' INTO TABLE drug FIELDS TERMINATED BY ',' LINES TERMINATED BY '\n' (disease,Medication)

SELECT drug FROM data where disease='Varicose veins' ORDER BY RAND() LIMIT 1


SELECT drug FROM data where disease='{dise}' ORDER BY RAND() LIMIT 1