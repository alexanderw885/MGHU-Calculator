from Quest import Quest
import Utils


def main():
    sere = Quest(10725)
    print(1 / sere.get_one_expected(num_shinies=2, part="Seregios Dissenter"))

    sim = (Utils.Full_simulate(0.05, 4, 8, 1000000))
    odds = 0
    for i, chance in enumerate(sim):
        odds += (i * chance)

    print(odds)
    test = Quest.init_from_name("A Thousand Blades of Wrath")
    print(test.A)


if __name__ == "__main__":
    main()