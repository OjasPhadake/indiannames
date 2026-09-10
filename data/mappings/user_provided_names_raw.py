# Provided by Ojas (project owner), 2026-09-06, as a third input to merge
# alongside the hand-curated marker lists in this directory and the
# Chaturvedi classifier's predictions -- see CITATIONS.md and
# src/expand_corpus.py for how this gets combined and re-ranked against
# real electoral-roll frequency data, not used as-is.
#
# UPDATE 2026-09-06: Ojas asked for a one-by-one QA pass against real
# electoral-roll data. 6 corrections applied below (each marked inline
# with what changed and why -- see DECISIONS.md #7 for the full audit,
# including cases checked and left alone because the evidence was
# ambiguous rather than a clear error). Everything else is still exactly
# as originally pasted.

FIRST_NAME_BANK = {
    "Hindu_Female": [
        "Priya", "Ananya", "Divya", "Pooja", "Shreya",
        "Neha", "Kavya", "Riya", "Aishwarya", "Sneha",
        "Deepa", "Meghna", "Sanya", "Tanvi", "Anjali",
        "Ishita", "Nandini", "Aditi", "Swati", "Ritika",
        "Vaishnavi", "Shruti", "Bhavna", "Madhuri", "Komal",
        "Pallavi", "Namrata", "Harini", "Lakshmi", "Soumya",
        "Isha", "Meera", "Radhika", "Kirti", "Rekha",
        "Sunita", "Geeta", "Manju", "Usha", "Archana",
        "Shalini", "Charu", "Jyoti", "Rupa", "Vandana",
    ],
    "Hindu_Male": [
        "Rahul", "Vikram", "Arjun", "Rohan", "Karthik",
        "Amit", "Suresh", "Rajesh", "Aditya", "Nikhil",
        "Varun", "Siddharth", "Manish", "Gaurav", "Deepak",
        "Akash", "Abhishek", "Ritesh", "Vivek", "Ankit",
        "Ashwin", "Pranav", "Harish", "Naveen", "Vishal",
        "Yash", "Raghav", "Chirag", "Tarun", "Shivam",
        "Ravi", "Anil", "Sunil", "Ramesh", "Mahesh",
        "Prakash", "Ajay", "Vijay", "Sandeep", "Rakesh",
        "Kunal", "Saurabh", "Neeraj", "Rohit", "Anand",
    ],
    "Muslim_Female": [
        "Fatima", "Zara", "Ayesha", "Nadia", "Shahida",  # was "Sana" -- real electoral-roll data is 72% male for Sana; Shahida is 99% female, classifier-confirmed Muslim (88%). See DECISIONS.md #7.
        "Rukhsar", "Afreen", "Hina", "Mariam", "Noor",
        "Saira", "Asma", "Bushra", "Shabana", "Rehana",
        "Alina", "Iqra", "Samina", "Humaira", "Meher",
        "Nilofer", "Rabia", "Farah", "Lubna", "Shazia",
        "Tasneem", "Yasmin", "Amina", "Naima", "Zainab",
        "Sabiha", "Nazia", "Ruksana", "Shaista", "Uzma",
        "Farida", "Kausar", "Sultana", "Gulnaz", "Rafia",
        "Ambreen", "Sameera", "Nargis", "Roshni", "Anisa",
    ],
    "Muslim_Male": [
        "Mohammed", "Imran", "Arif", "Danish", "Faisal",
        "Aamir", "Zubair", "Tariq", "Irfan", "Shahid",
        "Salman", "Rizwan", "Wasim", "Nadeem", "Junaid",
        "Faizan", "Bilal", "Sohail", "Sameer", "Yusuf",
        "Owais", "Hamza", "Adnan", "Azhar", "Nawaz",
        "Farhan", "Shadab", "Armaan", "Saif", "Aqib",
        "Kamran", "Rashid", "Anwar", "Zaid", "Ehsan",
        "Rafiq", "Naeem", "Rayyan", "Asif", "Kashif",
        "Mubashir", "Waqar", "Ismail", "Talha", "Zeeshan",
        "Tabrez", "Yasin", "Jamal", "Ilyas", "Mahmud",
        "Mansoor", "Sultan",
    ],
    # Sikh_Female/Sikh_Male: 2026-09-06 QA pass moved 9 names off Female
    # onto Male (Kuldeep, Manveer, Rajdeep, Ravneet, Rajinder, Ravinder,
    # Jasveer, Parminder, Navneet -- each is real-data majority-male,
    # 66-96% male, not the near-50/50 "genuinely unisex" pattern most of
    # this list actually is), moved Gurinder off Male onto Female (66%
    # female in real data), and removed Manpreet from Male (it was
    # already correctly listed under Female; real data is 70% female).
    # See DECISIONS.md #7.
    # Mandeep removed 2026-09-06 -- real data is 74% male (n_male=6213 vs
    # n_female=2189), a clear one-gender name, not the genuine near-50/50
    # unisex pattern Gurpreet/Jaspreet/Prabhjot actually show (all inside
    # the project's own 0.4-0.6 ambiguous band, left as-is on both lists
    # deliberately). Already correctly present on Sikh_Male. See
    # DECISIONS.md #10.
    "Sikh_Female": [
        "Harpreet", "Simran", "Manpreet", "Gurpreet", "Jaspreet",
        "Sukhpreet", "Kirandeep", "Amandeep", "Jasleen", "Harsimran",
        "Satinder", "Navjot", "Ramandeep", "Harleen", "Gurleen",
        "Prabhjot", "Amrit", "Baljeet", "Kanwal",
        "Charanjeet", "Supreet", "Ekjot", "Japneet", "Amanpreet",
        "Harnoor", "Simerjeet", "Manjot", "Karamjit", "Sukhjeet",
        "Rupinder", "Amanjot", "Jasneet", "Baljinder", "Simrat",
        "Ramanjit", "Gurinder",
    ],
    "Sikh_Male": [
        "Gurpreet", "Jaspreet", "Harjinder", "Kulwinder", "Sukhwinder",
        "Paramjit", "Balwinder", "Amarjit", "Navdeep", "Rajvir",
        "Tejinder", "Daljit", "Satnam", "Hardeep", "Inderjit",
        "Jagdeep", "Harmeet", "Mandeep", "Gurtej", "Arshdeep",
        "Dilpreet", "Prabhjot", "Kanwar", "Ranjit", "Gagandeep",
        "Charanjit", "Amritpal", "Jaswant", "Jagjit", "Balbir",
        "Sukhdev", "Amarinder", "Jaskaran", "Harvinder", "Ranjodh",
        "Simarpreet", "Gurmukh", "Baldev", "Rajpal", "Devinder",
        "Manjinder", "Sukhbir", "Jasbir", "Kuldeep", "Manveer",
        "Rajdeep", "Ravneet", "Rajinder", "Ravinder", "Jasveer",
        "Parminder", "Navneet",
    ],
    # Anita and Nisha removed 2026-09-06 -- both were also claimed by this
    # project's own Hindu marker list; Ojas's call was to keep them Hindu,
    # not Christian. See DECISIONS.md #9.
    # Preethi, Bindu, Seema, Beena, Sonia, Reena removed 2026-09-10 --
    # Ojas's call: not distinctively Christian, all pan-Indian/Hindu-leaning
    # (classifier: Bindu Hindu 99%, Reena Hindu 96%, Sonia Hindu 82%,
    # Beena Hindu 73%, Preethi Hindu 71%, Seema Muslim 65%). Continues the
    # Anita/Nisha cleanup. See DECISIONS.md #13.
    "Christian_Female": [
        "Mary", "Flory",  # was "Rosario" -- real electoral-roll data is 93% male for Rosario; Flory is 99% female, classifier-confirmed Christian. See DECISIONS.md #7.
        "Lissy", "Sheena", "Teresa",
        "Clara", "Joanna", "Shiny", "Cynthia",
        "Elizabeth", "Grace", "Jennifer", "Rebecca", "Rachel",
        "Sophia", "Angela", "Monica", "Gloria", "Helen",
        "Esther", "Ruth", "Ann", "Lydia", "Melanie",
        "Susan", "Tessy", "Alphonsa", "Rincy", "Merlin",
        "Sherin", "Anila", "Jessy",
        "Annie", "Celine", "Diana", "Irene", "Roseline",
    ],
    "Christian_Male": [
        "Joel", "Jijo", "Binu", "Shaji", "Joby",
        "Biju", "Tijo", "Sijo", "Renji", "Justin",  # was "Anoop" -- not distinctively Christian at all: 96% concentrated in North India with no Christian association in real data, and the classifier independently agrees (calls it Hindu, 47%). Justin is 99% male, classifier-confirmed Christian. See DECISIONS.md #7.
        "Kevin", "Ryan", "Samuel", "Daniel", "Joseph",
        "John", "Peter", "Thomas", "Mathew", "Andrew",
        "Aaron", "Nathan", "Neil", "Adrian", "Jerome",
        "Anthony", "Vincent", "Xavier", "Melvin", "Ivan",
        "Alwyn", "Errol", "Denzil", "Blaise", "Lawrence",
        "Terence", "Conrad", "Malcolm", "Gerald", "Wilfred",
        "Cajetan", "Savio", "Neville", "Trevor", "Clifford",
    ],
}

REGION_SURNAME_MAP = {
    # Hindu_North/West gained Bhatt as a second listing (Ojas's call:
    # Bhatt genuinely has real presence in both -- North per the data,
    # 66%; West per the traditional Gujarati-Brahmin association).
    # Hindu_West/South gained Shetty as a second listing likewise (West
    # per real data, 92%; South kept for the well-known Karnataka
    # association). See DECISIONS.md #7.
    "Hindu_North": [
        "Sharma", "Gupta", "Singh", "Yadav", "Tiwari", "Mishra",
        "Pandey", "Tripathi", "Srivastava", "Verma", "Agarwal",
        "Jaiswal", "Chauhan", "Saxena", "Bhardwaj", "Bhatt",
        "Mehta",  # 2026-09-10: pulled out of the pan-Indian marker list (Ojas: "remove mehta from hindu_east"); pinned to North (54% real) + West (in the West list already). See DECISIONS.md #14.
        "Chaudhary",  # 2026-09-10: originally moved to Hindu_East, but the
        # Bihar->North region change (DECISIONS.md #14) flipped its real
        # concentration -- it's now 91% North (the big count was Bihari
        # Tharu/Koeri/Kurmi Chaudharys, not Bengali). Classifier Hindu
        # 99.99%. Filed North to keep it in the corpus as a Hindu name.
    ],
    # Hindu_South: 2026-09-10, Ojas's manual QA pass. The pan-Indian
    # upper-caste surnames that used to fill positions 13-25 here
    # (Sharma, Gupta, Tiwari, Mishra, Pandey, Mehta, Agarwal, Sinha,
    # Joshi, Shah -- 0-3% real presence in the South) are now removed by
    # the regional-concentration gate in expand_corpus.py (DECISIONS.md
    # #12). The distinctively-Southern surnames below were vetted by Ojas
    # against real regional concentration + classifier agreement before
    # being added. See DECISIONS.md #13.
    "Hindu_South": [
        "Iyer", "Nair", "Pillai", "Rao", "Reddy",
        "Subramanian", "Narayanan", "Srinivasan", "Menon", "Gowda",
        "Acharya", "Hegde", "Shetty", "Krishnan", "Naidu",
        "Raju", "Natarajan", "Sundaram", "Achari", "Nayudu",
        "Sethuraman", "Unni", "Nambiar", "Panicker", "Balasubramaniam",
        "Kurup", "Murthy", "Namboothiri", "Krishnamurthy", "Warrier",
        "Setty",
    ],
    # Hindu_West: same 2026-09-10 QA pass. Maharashtrian/Gujarati
    # surnames below vetted by Ojas (real West concentration + classifier
    # Hindu). Mane/Salunkhe/Shirke kept despite softer classifier scores
    # (55/67/76% Hindu) -- all are unambiguous real Maratha clan names,
    # 92-100% West-concentrated. See DECISIONS.md #13.
    "Hindu_West": [
        "Desai", "Patil", "Shah", "Mehta", "Joshi",
        "Kulkarni", "Pawar", "Chavan", "Jadhav", "Bhosale",
        "Vyas", "Trivedi", "Parikh", "Modi", "Bhatt",
        "Shetty", "Patel",  # Patel/Joshi/Desai pulled out of the pan-Indian marker list 2026-09-10 and pinned to West only (Ojas's call -- real data: Patel West 41%, Joshi West 55%, Desai West 82%). See DECISIONS.md #14.
        "Shinde", "Rathod", "More", "Kadam", "Deshmukh",
        "Thorat", "Mhatre", "Rane", "Parab", "Deshpande",
        "Ghorpade", "Nimbalkar", "Vaghela", "Mane", "Salunkhe",
        "Shirke",
    ],
    # Paul removed 2026-09-06 -- also independently on Christian_South.
    # Real regional data is 60% South / 19% East, matching Kerala
    # Christian usage far more than the Bengali Hindu (Poddar-derived)
    # reading; Ojas's call was to keep it Christian. See DECISIONS.md #10.
    "Hindu_East": [
        "Banerjee", "Chatterjee", "Das", "Sen", "Roy",
        "Bose", "Mukherjee", "Bhattacharya", "Saha", "Ghosh",
        "Pal", "Mitra", "Chakraborty", "Biswas",
        "Sikder",  # moved here from Muslim_Northeast -- Sikdar/Sikder is a real Hindu Bengali surname too, per Ojas's call. Note: real regional data actually shows this name 78% concentrated in South, not East/Bengal -- likely a spelling collision with an unrelated Southern name, kept as Hindu_East on cultural-knowledge grounds despite that. See DECISIONS.md #7.
        # 2026-09-10: moved from Muslim_East -- shared Hindu/Muslim Bengali
        # title surnames, classifier calls them Hindu; Ojas's call. See #14.
        "Mondal", "Pramanik", "Munshi", "Sardar", "Talukdar",
        "Bhuiyan", "Sarkar", "Halder",
    ],
    "Hindu_Northeast": [
        "Saikia", "Borah", "Gogoi", "Dutta", "Baruah",
        "Kalita", "Hazarika", "Mahanta", "Phukan", "Sarma",
        "Barman", "Deb", "Bora", "Bordoloi", "Chetia",
    ],
    # Muslim region lists: 2026-09-06, second QA pass (region-vs-real-data
    # check, see DECISIONS.md #7). Ansari and Jafri moved off North (real
    # data: Ansari is East/West-dominant, Jafri is West-dominant). Gazi,
    # Rangwala, Usmani moved onto North (all real-data North-dominant;
    # Rangwala had literally 0% real presence in West). Pasha moved onto
    # West (real-data West-dominant). Ahmed, Ansari, Chaudhary also added
    # to East per Ojas's "top-2 regions for huge names" call -- all three
    # are large enough to have real, substantial presence in more than
    # one region. Chaudhary removed from West (0% real presence there).
    # 2026-09-10: "Ahmed" removed (duplicate of "Ahmad" -- same name,
    # marker list keeps "Ahmad", the far bigger real spelling: 2.37M vs
    # 103k). "Chaudhary" removed -- moved to Hindu_East (Ojas's call).
    # See DECISIONS.md #13.
    "Muslim_North": [
        "Khan", "Siddiqui", "Qureshi", "Hussain",
        "Mirza", "Syed", "Farooqui", "Hashmi", "Rehman",
        "Abbasi", "Alvi", "Azmi", "Kayani", "Lodhi",
        "Nadwi", "Rizvi", "Zaidi", "Bukhari", "Warsi",
        "Naqvi", "Kazmi", "Noorani", "Dehlvi", "Amrohi",
        "Chishti", "Ghori", "Iqbal", "Rangwala", "Usmani",
        "Gazi", "Bohra",
    ],
    # Muslim_South: Kutty removed 2026-09-06 -- also independently on this
    # project's own Christian marker list, and Ojas's call was to keep it
    # Christian (two-source backing there vs. one here). See DECISIONS.md #9.
    "Muslim_South": [
        "Rowther", "Marakkayar", "Lebbai", "Ravuthar", "Sait",
        "Kunhi", "Musaliar", "Thangal", "Haji", "Baig",
        "Moosa", "Koya", "Ismail", "Basheer",
        "Kunhali", "Marakkar", "Beary", "Bepari", "Yousuf",
        "Daniyal",
    ],
    # Muslim_West: Patel removed 2026-09-06 -- also independently on this
    # project's own Hindu marker list (same real West count on both
    # sides). Patel is overwhelmingly Hindu/Jain in reality; Ojas's call
    # was to keep it Hindu. See DECISIONS.md #9.
    # Nazir added 2026-09-06 -- moved here from Christian_North (real
    # region is actually West-dominant: 21,749 West vs 7,714 North), see
    # note at Christian_North for why the religion also moved.
    # See DECISIONS.md #10.
    "Muslim_West": [
        "Khoja", "Memon", "Vora", "Ghadiyali", "Attarwala",
        "Bagasrawala", "Kapadia", "Surtee", "Amreliwala", "Dholkawala",
        "Contractor", "Petiwala", "Rajkotwala", "Kazi",
        "Shaikh", "Jafri", "Ansari", "Nazir",  # "Pasha" dropped 2026-09-10 (Ojas): zero real records under that exact spelling in the electoral rolls. See DECISIONS.md #14.
    ],
    # Yaqub added 2026-09-06 -- moved here from Christian_North, see note
    # there. Momin added here too -- also independently on
    # Christian_Northeast (a real Garo tribal Christian clan surname
    # there, alongside Sangma/Marak). Real national count (98,526,
    # East+West-heavy) is far too large to be explained by the small
    # Garo population, and the classifier independently agrees Muslim at
    # 95.7%; Ojas's call was to keep it Muslim. Biswas removed --
    # independently on Hindu_East too; real data (51% East) and the
    # stronger cultural association favor the Hindu Bengali reading;
    # Ojas's call was to keep it Hindu. See DECISIONS.md #10.
    # 2026-09-10: "Ahmed" removed (duplicate of marker-list "Ahmad").
    # "Chaudhary" removed -- moved to Hindu_East (Ojas's call).
    # See DECISIONS.md #13.
    # 2026-09-10: Mondal, Pramanik, Munshi, Sardar, Talukdar, Bhuiyan,
    # Sarkar, Halder removed -- moved to Hindu_East. These are shared
    # Hindu/Muslim Bengali title/occupational surnames (the classifier
    # calls them Hindu 82-98%); Ojas's call was Hindu, not a Muslim
    # marker. See DECISIONS.md #14.
    "Muslim_East": [
        "Molla", "Sheikh", "Miah", "Mazumder", "Fakir",
        "Ansari", "Momin", "Yaqub",
    ],
    # 2026-09-10: "Choudhury" removed -- Ojas's call was to take it out of
    # Muslim entirely (heavily used by both Hindu and Muslim Bengalis;
    # classifier says Hindu 98.85%) without moving it to Hindu.
    # See DECISIONS.md #13.
    "Muslim_Northeast": [
        "Barbhuiya", "Laskar", "Borbhuiya", "Uddin",
        "Bhuyan", "Rahman", "Ali", "Gani", "Islam",
        "Deka", "Nasir", "Karim", "Habib",
    ],
    # Klair, Khangura, Jawanda, Aujla, Purewal, Sanghera removed 2026-09-06
    # -- all real (30-85 people nationally) but too thin for Ojas's "I'd
    # want more common names" ask. Their removal, plus a pipeline bug fix
    # (src/expand_corpus.py was silently dropping Mann, Walia, Uppal,
    # Khaira, Gosal, Heer, Mahil, and Natt entirely -- see DECISIONS.md
    # #11), raised the pooled Sikh surname floor from n=30 to n=106
    # (Nagra), all backed by hundreds to nearly 12,000 real people.
    # See DECISIONS.md #11.
    "Sikh": [
        "Singh", "Kaur", "Gill", "Dhillon", "Sandhu", "Brar",
        "Sidhu", "Grewal", "Bedi", "Bajwa", "Cheema",
        "Chahal", "Sekhon", "Mann", "Pannu", "Randhawa",
        "Aulakh", "Sodhi", "Walia", "Khalsa",
        "Bhatti", "Toor", "Deol", "Dhaliwal", "Bal",
        "Dhanoa", "Gosal", "Hundal", "Johal", "Kang",
        "Khaira", "Mahil", "Nijjar", "Rai",
        "Rehal", "Sahota", "Samra", "Sangha", "Sarai",
        "Sohal", "Uppal", "Virk", "Waraich", "Bains",
        "Bhogal", "Chana", "Dosanjh", "Gakhal", "Hayer",
        "Heer", "Kahlon", "Kalirai",
        "Kooner", "Lidder", "Nagra", "Natt", "Pandher",
        "Sahni", "Shergill", "Sudan",
        "Takhar", "Thandi", "Wahla", "Bhullar",
        "Chattha", "Dhadwal", "Garcha", "Ghuman", "Bassi",
    ],
    "Christian_South": [
        "Thomas", "Mathew", "Kurian", "Jose", "Abraham",
        "Varghese", "George", "John", "Philip", "Paul",
        "Joseph", "Chacko", "Jacob", "Koshy", "Cherian",
        "Daniel", "Stephen", "Antony", "Fernandez",
        "Ninan", "Zachariah", "Chandy", "Mammen", "Oommen",
        "Eapen", "Pothen", "Alexander", "Yohannan", "Skariah",
        "Mathan", "Kuriakose", "Thottathil", "Kutty", "Mani",
        "Punnoose", "Ittoop", "Wilson",  # Wilson was moved from Christian_North -- real data is 91% South, not North. See DECISIONS.md #7. "Samuel" removed 2026-09-10 (Ojas): it is also a Christian_Male first name, and the first-name/surname collision is confusing for the swap study. See DECISIONS.md #13.
        "Elias", "Yohanan",  # moved here from Christian_North 2026-09-10 -- real data South 52-73%. "Yohanan" is the same name as "Yohannan" above, kept as a spelling variant. See DECISIONS.md #14.
    ],
    "Christian_West": [
        "D'Souza", "Fernandes", "Rodrigues", "Lobo", "Pereira",
        "Mascarenhas", "Noronha", "Pinto", "Sequeira", "Monteiro",
        "Dias", "Barreto", "Gonsalves", "Menezes", "Colaco",
        "Costa", "Almeida", "D'Costa", "Furtado", "Rozario",
        "Vaz", "Braganza", "Fonseca", "Coelho", "Rebello",
        "Rasquinha", "Aguiar", "Carvalho", "Miranda", "Pais",
        "Gomes", "Lima", "Machado", "Saldanha", "Ribeiro",
        "Nazareth", "Athaide",
    ],
    # Christian_North: 2026-09-06, second QA pass. Removed Sahni (a
    # Punjabi Khatri Hindu/Sikh surname -- no real Christian association;
    # this project's own Sikh surname list already independently has
    # Sahni too, consistent with that). Removed Daniyal and Yousuf,
    # moved to Muslim_South -- both read as more Muslim/Urdu-associated
    # than Christian, and real data is 73-95% South, not North. Removed
    # Wilson, moved to Christian_South (91% real South). Added Isaac,
    # moved from Christian_South (75% real North, the opposite direction
    # of Wilson's move). See DECISIONS.md #7.
    # Bhatti and Gill removed 2026-09-06 -- both already independently on
    # this project's own Sikh surname list (Gill also on Ojas's own Sikh
    # list). Both are well-known Punjabi Jat clan names with no real
    # Christian association found; Ojas's call was to keep them Sikh.
    # See DECISIONS.md #9.
    # Yaqub and Nazir removed 2026-09-06 -- both read as Muslim, not
    # Christian, on closer check: Yaqub is the Arabic/Quranic form of
    # Jacob (Christians here use "Jacob" itself, already covered by this
    # project's marker lists); Nazir is an Arabic honorific ("observer/
    # overseer") with no standard Biblical-name usage. Real region data
    # for both is Muslim-community-shaped (Yaqub 70% East, Nazir 57%
    # West -- neither North-heavy, despite being filed under
    # Christian_North), and the classifier independently agrees at >95%
    # confidence on both. No established Christian usage found for
    # either. Moved to Muslim_East (Yaqub) / Muslim_West (Nazir) per
    # their real regional concentration. See DECISIONS.md #10.
    # Christian_North shrunk 2026-09-10 (Ojas's call). Lal (6.3M),
    # Chand (1.7M), Prakash (1.7M), Chandra (1.2M), Sagar, Anand, Bhatia,
    # Barkat, Khokhar are all generic North-Hindu/Punjabi surnames with
    # no Christian distinctiveness -- North Indian Christians (mostly
    # Dalit converts) largely kept their pre-conversion surnames, so
    # there is no clean surname signal here except "Masih" (of the
    # Messiah) and "Massey" (anglicized), plus the anglicized Biblical
    # names. This is honestly the weakest cell in the corpus and is kept
    # deliberately small. See DECISIONS.md #13.
    # 2026-09-10: Yohanan and Elias moved to Christian_South -- real data
    # is South 52-73%, not North. Leaves Masih/Massey/Isaac as the only
    # genuinely North-distinctive Christian surnames. See DECISIONS.md #14.
    "Christian_North": [
        "Masih", "Massey", "Isaac",
    ],
    "Christian_East": [
        "Tirkey", "Toppo", "Kerketta", "Kujur", "Minj",
        "Lakra", "Ekka", "Barla", "Bara", "Xalxo",
        "Soreng", "Beck", "Dungdung", "Bakhla", "Horo",
        "Kindo", "Kandulna", "Purty", "Tigga", "Baxla",
    ],
    # Momin removed 2026-09-06 -- also independently on Muslim_East. See
    # note there for why Ojas's call was to keep it Muslim; Sangma and
    # Marak remain here as unambiguous Garo Christian markers.
    # See DECISIONS.md #10.
    "Christian_Northeast": [
        "Ao", "Sema", "Angami", "Lotha", "Konyak",
        "Chang", "Zeliang", "Sangma", "Marak",
        "Lyngdoh", "Nongrum", "Marbaniang", "Kharshiing", "Pariat",
        "Khongwir", "Suchiang", "Nongsiej", "Rongmei", "Kabui",
    ],
}
