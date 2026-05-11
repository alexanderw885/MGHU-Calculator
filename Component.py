import sqlite3
from Quest import Quest
import Utils

class Component:
    name = ""
    id = 0
    quantity = 0
    quest_list = []
    quest_odds = []
    kill = []
    sub = []

    def __init__(self, id=0, quantity=1):
        self.id = id
        self.quantity = quantity
        if id <= 0:
            print("no provided component ID")
            exit(1)
        
        connect = sqlite3.connect("mhgu.db")
        cursor = connect.cursor()
        # Get item name
        res = cursor.execute("""
                             SELECT `name`
                             FROM `items`
                             WHERE `_id` = %d;
                             """ % (self.id))
        self.name = res.fetchone()[0]

        # Use the item id to create a list of tuples (quest, expected number of hunts)
        # Get ids for all quests with the item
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

        # place both quest and expected hunts in list together, then separate when storing in class vars
        quests = []
        for row in out:
            quest = Quest(row[0])

            carve = 0
            catch = 0
            for monster in quest.monsters:
                if self.name in monster.carves:
                    carve += monster.carves[self.name]
                if self.name in monster.captures:
                    catch += monster.captures[self.name]

            sub = False
            if self.name in quest.sub:
                sub = True

            kill = (carve >= catch)
            expected = quest.get_one_expected(carve=kill, num_shinies=0, subquest=sub, part=self.name)
            quests.append((quest, expected, kill, sub))

        quests.sort(key=lambda tup: tup[1], reverse=True)
        self.quest_list = []
        self.quest_odds = []
        for item in quests:
            self.quest_list.append(item[0])
            self.quest_odds.append(item[1])
            self.kill.append(item[2])
            self.sub.append(item[3])



def main():
    # Test 1: Contrary Scale, only can appear in 3 quests
    if True:
        test1 = Component(id=1455, quantity=1)
        print(test1.name)
        for i in range(0, len(test1.quest_list)):
            print(test1.quest_list[i].name, test1.quest_odds[i])
            print("  should take %f quests" % (test1.quantity / test1.quest_odds[i]))
            if(test1.kill[i]): print("  kill the monster")
            else: print("  capture the monster")
            if(test1.sub[i]): print("  complete the subquest")
    
        # Check name
        if test1.name != "Contrary Scale":
            print("Incorrect name, should be contrary scale.")
            print("currently named %s" % test1.name)
        # Check all length are the same
        if (len(test1.quest_list) != len(test1.quest_odds) or 
            len(test1.quest_list) != len(test1.kill) or
            len(test1.quest_list) != len(test1.sub)):
            print("quest list length does not match odds list length, both should be 3")
            print("quest list:", len(test1.quest_list))
            print("odds list length:", len(test1.quest_list))
            print("kill list length:", len(test1.kill))
            print("sub list length:", len(test1.sub))
        # Check all lengths are correct
        if len(test1.quest_list) != 3:
            print("List length does not equal 3")
            print("length:", len(test1.quest_list))

        # Check all quest names are correct
        q1 = "The Cry of Chaos"
        q2 = "Heaven and Hell"
        q3 = "Primal Screams"
        for quest in test1.quest_list:
            if (quest.name != q1 and
                quest.name != q2 and
                quest.name != q3):
                print("Invalid quest name: |%s|" % (quest.name))
        # Check quests are in correct order
        for i in range(0, len(test1.quest_odds) - 1):
            if test1.quest_odds[i] < test1.quest_odds[i+1]:
                print("quests are in incorrect order")

    print("done tests!\n\n")

    test1 = Component(id=Utils.get_item_id("Seregios Dissenter"), quantity=2)
    print(test1.name)
    for i in range(0, min(5, len(test1.quest_list))):
        print(test1.quest_list[i].name, test1.quest_odds[i])
        print("  should take %f quests" % (test1.quantity / test1.quest_odds[i]))
        if(test1.kill[i]): print("  kill the monster")
        else: print("  capture the monster")
        if(test1.sub[i]): print("  complete the subquest")


    


if __name__ == "__main__":
    main()