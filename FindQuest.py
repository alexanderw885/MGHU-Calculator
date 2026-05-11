import sqlite3
from Quest import Quest


def find_quest(item = "", id_in = 0, quantity = 1):

    connect = sqlite3.connect("mhgu.db")
    cursor = connect.cursor()

    if item == "" and id_in == 0:
        print("no item specified for find_quest")
        exit(1)

    # first, get item id
    elif item != "" and id_in == 0:
        res = cursor.execute("""
                            SELECT `_id`
                            FROM `items`
                            WHERE `name` LIKE "%s";
                            """ % (item))
        out = res.fetchone()
        if out == None:
            print("invalid item name")
            exit(1)
        id = out[0]

    elif item == "" and id_in != 0:
        res = cursor.execute("""
                             SELECT `name`
                             FROM `items`
                             WHERE `_id` = %d;
                             """ % (id_in))
        item = res.fetchone()[0]
        id = id_in

    else:
        print("Cannot specify both item name and id")
        exit(1)

    
    # print(id)

    # Use the item id to create a list of tuples (quest, expected number of hunts)
    res = cursor.execute("""
                        SELECT DISTINCT `quest_id`
                        FROM `quest_rewards`
                        WHERE `item_id` = %d
                        GROUP BY `quest_id`
                         """ % (id))
    out = res.fetchall()
    if len(out) == 0:
        print("this item is not a quest reward")
        exit(1)

    quests = []
    for row in out:
        quest = Quest(row[0])

        carve = 0
        catch = 0
        for monster in quest.monsters:
            if item in monster.carves:
                carve += monster.carves[item]
            if item in monster.captures:
                catch += monster.captures[item]

        sub = False
        if item in quest.sub:
            sub = True

        kill = (carve >= catch)
        expected = quest.get_one_expected(carve=kill, num_shinies=0, subquest=sub, part=item)
        quests.append((quest, quantity / expected, kill, sub))

    quests.sort(key=lambda tup: tup[1], reverse=False)

    return quests

    

    


def main():
    quests = find_quest("Seregios Dissenter", quantity=2)
    
    slay= "slay"
    if not quests[0][2]: 
        slay = "capture"
    print("The best quest to get a %s is \"%s\", which will take you on average %.2f quests to get all you need, if you break every part." % ("Seregios Dissenter", quests[0][0].name, quests[0][1]))
    print("for the best chances, make sure you %s the monster!" % (slay))
    if quests[0][3]:
        print("Also make sure you complete the subquest for the best odds")

    quests = find_quest(id_in=1420, quantity=2) #1420
    
    slay= "slay"
    if not quests[0][2]: 
        slay = "capture"
    print("The best quest to get a %s is \"%s\", which will take you on average %.2f quests to get all you need, if you break every part." % ("Seregios Dissenter", quests[0][0].name, quests[0][1]))
    print("for the best chances, make sure you %s the monster!" % (slay))
    if quests[0][3]:
        print("Also make sure you complete the subquest for the best odds")

    test_id = 1463
    testing = find_quest(id_in = test_id, quantity = 3)
    if not testing[0][2]: 
        slay = "capture"
    print("The best quest to get item %d is \"%s\", which will take you on average %.2f quests to get all you need, if you break every part." % (test_id, testing[0][0].name, testing[0][1]))
    print("for the best chances, make sure you %s the monster!" % (slay))
    if testing[0][3]:
        print("Also make sure you complete the subquest for the best odds")

    return


if __name__ == "__main__":
    main()