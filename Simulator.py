import os
import Quest

def main():

    quest = Quest.Quest.init_from_name("Tusked Tantrum")
    raw = quest.raw_drops

    chances_A = []
    chances_B = []
    chances_sub = []
    chances_catch = []
    chances_carve = []
    for row in raw:
        name = row[1].replace(" ", "_") # clean names, replace spaces with underscore
        if row[3] == 'A':
            chances_A.append((name, row[2], row[4]/100))
        if row[3] == 'B':
            chances_B.append((name, row[2], row[4]/100))
        if row[3] == 'Sub':
            chances_sub.append((name, row[2], row[4]/100))

    for monster in quest.monsters:
        mon_name = monster.name
        raw = monster.raw_data

        for row in raw:
            name = row[0].replace(" ", "_") # clean names, replace spaces with underscore
            if row[1] == 'Body Carve':
                chances_carve.append((name, row[2], row[3]/100))
            if row[1] == 'Capture':
                chances_catch.append((name, row[2], row[3]/100))

    if not (os.path.exists("drop_data")):
        os.makedirs("drop_data")

    drop_A = open("drop_data/A", 'w')
    drop_A.write("name,amount,chance")
    for row in chances_A:
        drop_A.write('\n' + row[0] + ',' + str(row[1]) + ',' + str(row[2]))
    drop_A.close()
    
    drop_B = open("drop_data/B", 'w')
    drop_B.write("name,amount chance")
    for row in chances_B:
        drop_B.write('\n' + row[0] + ',' + str(row[1]) + ',' + str(row[2]))
    drop_B.close()
    
    drop_sub = open("drop_data/sub", 'w')
    drop_sub.write("name,amount,chance")
    for row in chances_sub:
        drop_sub.write('\n' + row[0] + ',' + str(row[1]) + ',' + str(row[2]))
    drop_sub.close()
    
    drop_catch = open("drop_data/catch", 'w')
    drop_catch.write("name,amount,chance")
    for row in chances_catch:
        drop_catch.write('\n' + row[0] + ',' + str(row[1]) + ',' + str(row[2]))
    drop_catch.close()
    
    drop_carve = open("drop_data/carve", 'w')
    drop_carve.write("name,amount,chance")
    for row in chances_carve:
        drop_carve.write('\n' + row[0] + ',' + str(row[1]) + ',' + str(row[2]))
    drop_carve.close()
    
    


if __name__ == "__main__":
    main()