from Quest import Quest
from Monster import Monster

def main():
    tetsu = Quest.init_from_name("Tusked Tantrum")
    print("A")
    for i in tetsu.A:
        print(i, tetsu.A[i])
    print("\n")

    print("B")
    for i in tetsu.B:
        print(i, tetsu.B[i])
    print("\n")

    print("Sub")
    for i in tetsu.sub:
        print(i, tetsu.sub[i])
    print("\n")

    print("carves")
    for i in tetsu.monsters:
        print(i.name)
        for part in i.carves:
            print(part, i.carves[part])



if __name__ == "__main__":
    main()