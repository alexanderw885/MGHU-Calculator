import random
import math
import sqlite3

def Full_simulate(drop_chance, min_rewards, max_rewards, num_simulations):


    received = []

    # Each loop is one reward screen
    for quest in range(0, num_simulations):
        num_got = 0
        # Guaranteed rewards
        for i in range(0, min_rewards):
            if random.random() <= drop_chance:
                num_got += 1
            
        # roll rest of the rewards
        for i in range(min_rewards, max_rewards):
            if random.random() >= 22/32:
                break
            if random.random() <= drop_chance:
                num_got += 1

        received.append(num_got)


    stats = [0] * (max_rewards + 1)
    for i in received:
        stats[i] += 1
    
    for i in range(0, len(stats)):
        stats[i] /= len(received)

    return stats


def Calculate_drops(drop_chance, min_rewards, max_rewards, odds_of_more = 22/32):
    """
    returns list of probabilities showing chances of getting x of a given item

    drop_chance: percent chance a reward slot has the item. Accepts values 0-1
    min_rewards: the minimum number of reward slots
    max_rewards: the maximum number of reward slots
    odds_of_more: the chance of getting another reward slot
      The default value is 22/32, but this can be changed to use this function in other scenarios such as capturing, or with the carver skill

    A-rewards give 4-8 slots
    B-rewards give 2-8 slots
    Sub-rewards give 1-4 slots

    Carves get 3 slots
    Captures get 2-3 slots with chance 22/32
    part breaks get one slot each

    MHGU calculates the number of reward slots by:
      - start with the minimum number of slots
      - roll for extra reward slot, there's odds_of_more% chance of getting one more
        - if successful, roll again
        - if unsuccessful or you reach the maximum number of rewards, stop.
    """

    if drop_chance > 1:
        print("Expected drop_chance less than 1")
        print("given value:", drop_chance)
        exit(1)

    # Get probability of each number of quest rewards
    probs = [0] * (max_rewards + 1)
    for i in range(min_rewards, (max_rewards + 1)):
        probs[i] = (odds_of_more)**(i - min_rewards) * (1-odds_of_more)
    probs[max_rewards] /= 1 - odds_of_more


    stats = [0] * (max_rewards + 1)

    # loop through each possible number of rewards
    for num_rewards, probability in enumerate(probs):
        for x in range(0, num_rewards + 1):
            #X~BIN(num_rewards, drop_chance)
            #P(X = x) * probability
            chance = math.comb(num_rewards, x) * (drop_chance**x) * ((1-drop_chance)**(num_rewards - x))
            stats[x] += (chance * probability)

    return stats


def get_item_id(name = ""):
    if len(name) <= 0:
        print("did not provide item name")
        exit(1)

    connect = sqlite3.connect("mhgu.db")
    cursor = connect.cursor()
    res = cursor.execute("""
                         SELECT `_id`
                         FROM `items`
                         WHERE `name` LIKE "%s";
                         """ % (name))
    return res.fetchone()[0]
    