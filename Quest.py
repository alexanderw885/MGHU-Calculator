import sqlite3
from Monster import Monster
import Utils

class Quest:
    name = ""
    id = 0
    rank = ""
    A = {}
    B = {}
    CD = {}
    sub = {}
    raw_drops = ()
    monsters = []
    


    def init_from_name(name):
        connect = sqlite3.connect("mhgu.db")
        cursor = connect.cursor()
        res = cursor.execute("""
                             SELECT `_id`
                             FROM `quests`
                             WHERE `name` LIKE "%s";
                             """ % (name))
        out = res.fetchall()
        if len(out) == 0:
            print("invalid name")
            exit(1)
        return Quest(out[0][0])        

    def __init__(self, id):
        self.name = ""
        self.id = id
        self.rank = ""
        self.A = {}
        self.B = {}
        self.CD = {}
        self.sub = {}
        self.raw_drops = ()
        self.monsters = []

        # Connect to sqlite to get name
        connect = sqlite3.connect("mhgu.db")
        cursor = connect.cursor()
        res = cursor.execute("""SELECT `name`, `rank`
                                FROM `quests`
                                WHERE `_id` = %d""" % (self.id))
        out = res.fetchone()
        self.name = out[0]
        self.rank = out[1]


        #################
        # Get reward data
        #################
        res = cursor.execute("""SELECT `_id`, `name`, `stack_size`, `reward_slot`, `percentage`
                                FROM `items`
                                JOIN
                                (
                                  SELECT item_id, `stack_size`, `reward_slot`, `percentage`
                                  FROM `quest_rewards`
                                  WHERE `quest_id` = %d
                                ) AS t
                                ON(`items`.`_id` = `t`.`item_id`)
                                ORDER BY `percentage` DESC;""" % (self.id))


        self.raw_drops = res.fetchall()

        A100 = []
        B100 = []
        Sub100 = []
        for item in self.raw_drops:

            # Calculate expected for A rewards
            if item[3] == "A":
                #store 100% items to account for after
                if item[4] == 100:
                    A100.append(item)
                    continue
                reward = Utils.Calculate_drops(item[4] / 100, 4 - len(item) // 5, 8 - len(item) // 5)
                # Calculate expected value of reward
                expected = 0
                for i , chance in enumerate(reward):
                    expected += (i * chance)
                expected *= item[2]
                if item[1] in self.A:
                    self.A[item[1]] += expected
                else:
                    self.A[item[1]] = expected

            #Calculate expected for B rewards
            elif item[3] == "B":
                if item[4] == 100:
                    B100.append(item)
                    continue
                reward = Utils.Calculate_drops(item[4] / 100, 2 - len(item) // 5, 8 - len(item) // 5)
                # Calculate expected value of reward
                expected = 0
                for i , chance in enumerate(reward):
                    expected += (i * chance)
                expected *= item[2]
                if item[1] in self.B:
                    self.B[item[1]] += expected
                else:
                    self.B[item[1]] = expected

            # Calculate expected for subquest rewards
            elif item[3] == "Sub":
                if item[4] == 100:
                    Sub100.append(item)
                    continue
                reward = Utils.Calculate_drops(item[4] / 100, 1 - len(item) // 5, 4 - len(item) // 5)
                # Calculate expected value of reward
                expected = 0
                for i , chance in enumerate(reward):
                    expected += (i * chance)
                expected *= item[2]
                if item[1] in self.sub:
                    self.sub[item[1]] += expected
                else:
                    self.sub[item[1]] = expected

            # Calculate expected for C and D rewards
            # It is assumed that each reward always gives one slot
            elif item[3][0] == "C" or item[3][0] == "D":
                if item[1] in self.CD:
                    self.CD[item[1]] += (item[2] * item[4] / 100)
                else:
                    self.CD[item[1]] = (item[2] * item[4] / 100)

        # Adding 100% items
        for item in A100:
            if item[1] in self.A:
                self.A[item[1]] += item[2]
            else:
                self.A[item[1]] = item[2]

        for item in B100:
            if item[1] in self.B:
                self.B[item[1]] += item[2]
            else:
                self.B[item[1]] = item[2]

        for item in Sub100:
            if item[1] in self.sub:
                self.sub[item[1]] += item[2]
            else:
                self.sub[item[1]] = item[2]

        ##################
        # Get monster data
        ##################
        res = cursor.execute("""
                            SELECT *
                            FROM `monsters`
                            JOIN
                            (
                            SELECT `monster_id`
                            FROM `monster_to_quest`
                            WHERE `quest_id` = %d
                                AND `unstable` = FALSE
                            ) as t
                            ON(`monsters`.`_id` = `t`.`monster_id`);
                             """ % (self.id))
        results = res.fetchall()
        for i, mon in enumerate(results):
            self.monsters.append(Monster(mon[0], self.rank))


    def get_all_expected(self, 
                         carve = True, 
                         break_part = True, 
                         num_shinies = 0, 
                         subquest = True):
        out = {}

        for monster in self.monsters:
            mon_out = monster.get_all_expected(carve, break_part, num_shinies)
            
            for item in mon_out:
                if item not in out:
                    out[item] = 0
                out[item] += mon_out[item]

        for item in self.A:
            if item not in out:
                out[item] = 0
            out[item] += self.A[item]

        for item in self.B:
            if item not in out:
                out[item] = 0
            out[item] += self.B[item]

        for item in self.CD:
            if item not in out:
                out[item] = 0
            out[item] += self.CD[item]

        if subquest:
            for item in self.sub:
                if item not in out:
                    out[item] = 0
                out[item] += self.sub[item]

        return out
    
    def get_one_expected(self, 
                         carve = True, 
                         break_part = True, 
                         num_shinies = 0, 
                         subquest = True,
                         part = ""):
        if part == "": 
            return -1

        out = 0
        
        for monster in self.monsters:
            out += monster.get_one_expected(carve, break_part, num_shinies, part)

        for item in self.A:
            if item == part:
                out += self.A[item]

        for item in self.B:
            if item == part:
                out += self.B[item]

        for item in self.CD:
            if item == part:
                out += self.CD[item]

        if subquest:
            for item in self.sub:
                if item == part:
                    out += self.sub[item]
            

        return out

                


def main():
    runTests = True
    # Horns 'o Plenty test for A, B, Sub rewards
    if runTests:
        print("#######################")
        print("Test 1: Horns 'o Plenty")
        print("#######################")
        test1 = Quest(104)
        if(test1.name != "Horns o' Plenty"):
            print("Name Error")
                
        
        #Test against some simulated values
        Nulberry = Utils.Full_simulate(0.18, 3, 7, 1000000)
        NulEx = 0
        for i, chance in enumerate(Nulberry):
            NulEx += (chance * i)
        NulEx *= 2
        if abs(test1.A["Nulberry"] - NulEx) >= 0.01:
            print("inaccurate Nulberry test")
            print("Expected:", NulEx)
            print("Got:", test1.A["Nulberry"])

        WarmPelt = Utils.Full_simulate(0.16, 3, 7, 1000000)
        WarmDouble = Utils.Full_simulate(0.05, 3, 7, 1000000)
        WarmEx = 0
        for i in range(0, len(WarmPelt)):
            WarmEx += (WarmPelt[i] * i) + (WarmDouble[i] * i * 2)
        WarmEx += 2 # 100% reward
        if abs(test1.A["Warm Pelt"] - WarmEx) >= 0.01:
            print("Inaccurate Warm Pelt test")
            print("Expected:", WarmEx)
            print("Got:", test1.A["Warm Pelt"])

        RawMeat = Utils.Full_simulate(0.23, 3, 7, 1000000)
        RawEx = 0
        for i, chance in enumerate(RawMeat):
            RawEx += (i * chance)
        if abs(test1.A["Raw Meat"] - RawEx) >= 0.1:
            print("Inaccurate Raw Meat test")
            print("Expected:", RawEx)
            print("Got:", test1.A["Raw Meat"])


    # Surprise! test for C and D rewards
    if runTests:
        print("#################")
        print("Test 2: Surprise!")
        print("#################")
        test2 = Quest(11111)
        if test2.name != "Surprise!":
            print("Error, name is incorrect")
        hornEx = (2*.5)+(1*.3)+(3*.2)+2
        if abs(test2.CD["Horns Coin"] - hornEx) >= 0.01:
            print("Inaccurate Horn Coin test")
            print("Expected:", hornEx)
            print("Got:", test2.CD["Horns Coin"])

    # Greatest Hit test for monsters not being the same I hope
    if runTests:
        print("#####################")
        print("Test 3: Greatest Hits")
        print("#####################")
        test3 = Quest(1030)
        if test3.name != "Advanced: Guild's Greatest Hit":
            print("Name Error")


        ex = test3.get_all_expected()
        # for item in ex: print(item, ex[item])

        if test3.monsters[0].get_all_expected() == test3.monsters[1].get_all_expected():
            print("both monsters have same expected values")
            print("that isn't a good thing")
        if test3.monsters[0].name == test3.monsters[1].name:
            print("both monsters have the same name???")
        if test3.monsters[0].id == test3.monsters[1].id:
            print("both monsters have the same id????")
        if test3.monsters[0].raw_data == test3.monsters[1].raw_data:
            print("both monsters have the same raw data?????")
        if test3.monsters[0].carves == test3.monsters[1].carves:
            print("same carves")
        if test3.monsters[0].captures == test3.monsters[1].captures:
            print("same captures")
        if test3.monsters[0].breaks == test3.monsters[1].breaks:
            print("same breaks")
        if test3.monsters[0].shinies == test3.monsters[1].shinies:
            print("same shinies")

        all_expected = test3.get_all_expected(num_shinies=2)
        for item in all_expected:
            one_expected = test3.get_one_expected(num_shinies=2, part=item)
            if one_expected != all_expected[item]:
                print("one_expected not matching all_expected on item:", item)
                print("all_expected:", all_expected[item])
                print("one expected:", one_expected)

    test4 = Quest(1011026)
    print(test4.name)
    print(test4.get_one_expected(part="S.Magala Purifier"))

            



    print("Done tests!")

    
        

    


if __name__ == "__main__":
    main()