import sqlite3
import math
from Quest import Quest
from Monster import Monster
from Component import Component

def greedy_rare(comp_list):
    if len(comp_list) <= 0:
        print("did not provide component list to greedy_rare algorithm")
        exit(1)

    # Create list to hold amount of items gathered
    collected = [0] * len(comp_list)

    # List of quests to do in order to get all items
    quest_out = []

    while True:
        # Calculate which item takes the longest to collect
        rarest_index = -1
        num_quests = -1
        for i, component in enumerate(comp_list):
            if component.quantity <= collected[i]:
                continue

            attempts_needed = (component.quantity -collected[i]) / component.quest_odds[0]
            if attempts_needed > num_quests:
                num_quests = attempts_needed
                rarest_index = i
        if rarest_index < 0:
            break
        print()
        print("rarest component is %s" % (comp_list[rarest_index].name))

        # Add expected to each component as though the quest for the rarest was done as many times as needed
        num_quests = math.ceil(num_quests)
        quest_to_do = comp_list[rarest_index].quest_list[0]
        carve = comp_list[rarest_index].kill[0]
        sub = comp_list[rarest_index].sub[0]
        print("the best quest is", quest_to_do.name)
        for i, component in enumerate(comp_list):
            # print(component.name)
            # print("carve:", carve)
            # print("sub:", sub)
            collected[i] += (quest_to_do.get_one_expected(carve=carve, subquest=sub, part = component.name)) * num_quests

        for i in range(0, num_quests):
            quest_out.append(quest_to_do)
        

        print(collected)
        # break
    print("out of loop")
    print("Final list of quests:")
    for i in quest_out:
        print(i.name)


def total_value(comp_list):
    if len(comp_list) <= 0:
        print("did not provide component list to total_value algorithm")
        exit(1)

def armor_planner(armor = ""):
    if armor == "":
        print("No armor given")
        exit(1)

    connect = sqlite3.connect("mhgu.db")
    cursor = connect.cursor()
    res = cursor.execute("""
                        SELECT `component_item_id`, `quantity`
                        FROM `components`
                        WHERE `created_item_id` in
                        (
                          SELECT `_id`
                          FROM `items`
                          WHERE `name` LIKE "%s"
                        )""" % (armor))
    component_list = []
    for item in res.fetchall():
        component_list.append(Component(id=item[0], quantity=item[1]))



    for item in component_list:
        print(item.name, "    ",  item.quantity, "    ", item.quest_list[0].name)

    greedy_rare(component_list)
    

    

    

def main():
    list = armor_planner("Chaos Greaves")
    return

if __name__ == "__main__":
    main()