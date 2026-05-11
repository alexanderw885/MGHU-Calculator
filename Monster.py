import sqlite3
import Utils

class Monster:
    name = ""
    id = 0
    carves = {}
    captures = {}
    breaks = {} # Includes tail carving
    shinies = {}
    raw_data = ()

    def __init__(self, id, rank):
        self.id = id
        self.rank = rank
        self.name = ""
        self.carves = {}
        self.captures = {}
        self.breaks = {}
        self.shinies = {}
        self.raw_data = ()

        # Get name
        connect = sqlite3.connect("mhgu.db")
        cursor = connect.cursor()
        res = cursor.execute("""
                            SELECT `name`
                            FROM `monsters`
                            WHERE `_id` = %d
                             """ % (self.id))
        self.name = res.fetchone()[0]

        res = cursor.execute("""
                            SELECT `items`.`name`, `condition`, `stack_size`, `percentage`
                            FROM `hunting_rewards`
                            JOIN `items`
                            ON (`hunting_rewards`.`item_id` = `items`.`_id`)
                            WHERE `monster_id` = %d
                            AND `rank` LIKE "%s"
                            AND `condition` NOT LIKE "Meow%%";
                             """ % (self.id, self.rank))
        self.raw_data = res.fetchall()

        for item in self.raw_data:
            # Expected carve values
            if item[1] == "Body Carve":
                reward = Utils.Calculate_drops(item[3] / 100, 3, 3)
                expected = 0
                for i, chance in enumerate(reward):
                    expected += (i * chance)
                expected *= item[2]

                if item[0] in self.carves:
                    self.carves[item[0]] += expected
                else:
                    self.carves[item[0]] = expected


            # Expected capture values
            elif item[1] == "Capture":
                reward = Utils.Calculate_drops(item[3] / 100, 2, 3)
                expected = 0
                for i, chance in enumerate(reward):
                    expected += (i * chance)
                expected *= item[2]
                if item[0] in self.captures:
                    self.captures[item[0]] += expected
                else:
                    self.captures[item[0]] = expected

            # Shiny values
            # This does not account for how many shinies you get,
            # just the odds of each item for any given shiny
            elif item[1] == "Shiny":
                if item[0] in self.shinies:
                    self.shinies[item[0]] += (item[3] * item[2] / 100)
                else:
                    self.shinies[item[0]] = (item[3] * item[2] / 100)

            # Expected part break values
            # This includes carves, Zinogre gathering, misc. items
            # Currently only expectes a single item from each method
            else:
                if item[1] not in self.breaks:
                    self.breaks[item[1]] = {}
                if item[0] not in self.breaks[item[1]]:
                    self.breaks[item[1]][item[0]] = 0
                self.breaks[item[1]][item[0]] += (item[3] * item[2] / 100)




    def get_all_expected(self, carve = True, break_part = True, num_shinies = 0):

        out = {}
        # get expecteds from carves
        if carve:
            for item in self.carves:
                if item not in out:
                    out[item] = 0
                out[item] += self.carves[item]
        # get expecteds from captures
        else:
            for item in self.captures:
                if item not in out:
                    out[item] = 0
                out[item] += self.captures[item]
        # get expected from part breaks
        if break_part:
            for part in self.breaks:
                for item in self.breaks[part]:
                    if item not in out:
                        out[item] = 0
                    out[item] += self.breaks[part][item]
        # get expected from shinies
        if num_shinies > 0:
            for item in self.shinies:
                if item not in out:
                    out[item] = 0
                out[item] += (self.shinies[item] * num_shinies)
        
        return out
    
    def get_one_expected(self, 
                         carve = True, 
                         break_part = True, 
                         num_shinies = 0,
                         part = ""):
        if part == "": return -1
        out = 0

        # Get expected from carves
        if carve:
            if part in self.carves:
                out += self.carves[part]
        # get expected from captures
        else:
            if part in self.captures:
                out += self.captures[part]
        
        # get expected from part breaks
        if break_part:
            for breaks in self.breaks:
                if part in self.breaks[breaks]:
                        out += self.breaks[breaks][part]

        # get expected from shinies
        if num_shinies > 0:
            if part in self.shinies:
                out += (self.shinies[part] * num_shinies)

        return out
    
    def cap_or_kill(self, part = ""):
        if part == "": return -1


            


def main():
    runTests = True
    # HR Astalos to test rewards
    if runTests:
        print("Test 1: high-rank Astalos")
        test1 = Monster(81, "HR")
        if test1.name != "Astalos":
            print("Name is incorrect")
        if test1.rank != "HR":
            print("Incorrect rank")

        # carve test
        electrogem = Utils.Full_simulate(0.03, 3, 3, 1000000)
        elecEx = 0
        for i, chance in enumerate(electrogem):
            elecEx += (chance * i)
        if abs(test1.carves["Astalos Electrogem"] - elecEx) >= 0.01:
            print("Inaccurate Electrogem test")
            print("Expected:", elecEx)
            print("Got:", test1.carves["Astalos Electrogem"])

        # capture test
        memb = Utils.Full_simulate(0.08, 2, 3, 1000000)
        membEx = 0
        for i, chance in enumerate(memb):
            membEx += (chance * i)
        membEx *= 2
        if abs(test1.captures["Astalos Membrane"] - membEx) >= 0.01:
            print("Inaccurate capture scale test")
            print("Expected:", membEx)
            print("Got:", test1.captures["Astalos Scale+"])

        # shiny test
        tear = 0.38
        if abs(test1.shinies["Wyvern Tear"] - tear) != 0:
            print("Inaccurate shiny test")
            print("Expected:", tear)
            print("Got:", test1.shinies["Wyvern Tear"])

        # part break test
        talon = 0.2
        if abs(test1.breaks["Break Wings"]["Astalos Wingtalon"] - talon) != 0:
            print("Inaccurate break test")
            print("Expected:", talon)
            print("Got:", test1.breaks["Break Wings"]["Astalos Wingtalon"])

        expecteds = test1.get_all_expected(True, True, 2)
        # for i in expecteds: print(i, expecteds[i])

        shell = test1.get_one_expected(True, True, 2, "Astalos Shell+")
        if expecteds["Astalos Shell+"] != shell:
            print("Inaccurate expected test")
            print("get all expected Astalos Shell+:", expecteds["Astalos Shell+"])
            print("get single expected:", shell)
    print("Done all tests!")

    # nonexistant item test
    zoom = test1.get_one_expected(True, True, 100, "Zoomies")
    if zoom != 0:
        print("get_one_expected thinks zoomies is an item")
        print("The expected number of zoomies per quest is:", zoom)

    # get_one to get_all expected test
    all_expected = test1.get_all_expected(num_shinies=2)
    for item in all_expected:
        one_expected = test1.get_one_expected(num_shinies=2, part=item)
        if one_expected != all_expected[item]:
                print("one_expected not matching all_expected on item:", item)
                print("all_expected:", all_expected[item])
                print("one expected:", one_expected)



if __name__ == "__main__":
    main()