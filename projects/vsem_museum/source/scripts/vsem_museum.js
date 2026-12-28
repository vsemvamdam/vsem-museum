import { Instance, Entities, Console } from "cs_script/point_script";

const DATA={"galleries":[{"x":-696,"y":255,"en":"SERVICE  II","ru":"Служба II","sub":"Service medals, 2021–2027","detail":"Медали за службу с 2021 по 2027 год","start":0,"count":42},{"x":696,"y":255,"en":"SERVICE  I","ru":"Служба I","sub":"Service medals, 2015–2020","detail":"Медали за службу с 2015 по 2020 год","start":42,"count":33},{"x":-696,"y":768,"en":"TROPHIES","ru":"Кубки","sub":"Tournament trophies and placements","detail":"Кубки и награды за места на турнирах","start":75,"count":28},{"x":696,"y":768,"en":"MAJOR  /  PREMIER","ru":"Мейджоры","sub":"Recent event coins and Premier seasons","detail":"Монеты турниров и сезонов Premier","start":103,"count":45},{"x":-696,"y":1281,"en":"OPERATIONS","ru":"Операции","sub":"Operation coins by finish","detail":"Монеты операций разных уровней","start":148,"count":37},{"x":696,"y":1281,"en":"PINS","ru":"Значки","sub":"Collectible pins from the series","detail":"Коллекционные значки разных серий","start":185,"count":33},{"x":-696,"y":1794,"en":"MAPS  A–L","ru":"Карты A–L","sub":"Map coins from Abbey to Log","detail":"Монеты карт от Abbey до Log","start":218,"count":43},{"x":696,"y":1794,"en":"MAPS  M–Z","ru":"Карты M–Z","sub":"Map coins from Marquis to Zoo","detail":"Монеты карт от Marquis до Zoo","start":261,"count":30},{"x":-696,"y":2307,"en":"PICK EM","ru":"Прогнозы","sub":"Early prediction contests","detail":"Награды ранних конкурсов прогнозов","start":291,"count":38},{"x":696,"y":2307,"en":"ARCHIVE","ru":"Архив","sub":"Fantasy awards, veteran and anniversary items","detail":"Награды Fantasy, ветеранские и юбилейные предметы","start":329,"count":21}],"items":[{"id":0,"room":0,"title":"Service | 2021 | Lv 1","pos":[-1131.0,217,55.0],"scale":4.1188,"center":[0.0,-0.0,-0.0]},{"id":1,"room":0,"title":"Service | 2021 | Lv 2","pos":[-1073.0,217,55.0],"scale":4.1188,"center":[0.0,-0.0,-0.0]},{"id":2,"room":0,"title":"Service | 2021 | Lv 3","pos":[-1015.0,217,55.0],"scale":4.1188,"center":[0.0,-0.0,-0.0]},{"id":3,"room":0,"title":"Service | 2021 | Lv 4","pos":[-957.0,217,55.0],"scale":4.1188,"center":[0.0,-0.0,-0.0]},{"id":4,"room":0,"title":"Service | 2021 | Lv 5","pos":[-899.0,217,55.0],"scale":4.1188,"center":[0.0,-0.0,-0.0]},{"id":5,"room":0,"title":"Service | 2021 | Lv 6","pos":[-841.0,217,55.0],"scale":4.1188,"center":[0.0,-0.0,-0.0]},{"id":6,"room":0,"title":"Service | 2022 | Lv 1","pos":[-783.0,217,55.0],"scale":4.7142,"center":[0.0,0.0,0.0]},{"id":7,"room":0,"title":"Service | 2022 | Lv 2","pos":[-725.0,217,55.0],"scale":4.7142,"center":[0.0,0.0,0.0]},{"id":8,"room":0,"title":"Service | 2022 | Lv 3","pos":[-667.0,217,55.0],"scale":4.7142,"center":[0.0,0.0,0.0]},{"id":9,"room":0,"title":"Service | 2022 | Lv 4","pos":[-609.0,217,55.0],"scale":4.7142,"center":[0.0,0.0,0.0]},{"id":10,"room":0,"title":"Service | 2022 | Lv 5","pos":[-551.0,217,55.0],"scale":4.7142,"center":[0.0,0.0,0.0]},{"id":11,"room":0,"title":"Service | 2022 | Lv 6","pos":[-493.0,217,55.0],"scale":4.7142,"center":[0.0,0.0,0.0]},{"id":12,"room":0,"title":"Service | 2023 | Lv 1","pos":[-435.0,217,55.0],"scale":4.7331,"center":[0.0,0.0,0.0]},{"id":13,"room":0,"title":"Service | 2023 | Lv 2","pos":[-377.0,217,55.0],"scale":4.7331,"center":[0.0,0.0,0.0]},{"id":14,"room":0,"title":"Service | 2023 | Lv 3","pos":[-319.0,217,55.0],"scale":4.7331,"center":[0.0,0.0,0.0]},{"id":15,"room":0,"title":"Service | 2023 | Lv 4","pos":[-261.0,217,55.0],"scale":4.7331,"center":[0.0,0.0,0.0]},{"id":16,"room":0,"title":"Service | 2023 | Lv 5","pos":[-1131.0,217,112.0],"scale":4.7331,"center":[0.0,0.0,0.0]},{"id":17,"room":0,"title":"Service | 2023 | Lv 6","pos":[-1073.0,217,112.0],"scale":4.7331,"center":[0.0,0.0,0.0]},{"id":18,"room":0,"title":"Service | 2024 | Lv 1","pos":[-1015.0,217,112.0],"scale":4.1554,"center":[-0.0149,0.4937,-0.4661]},{"id":19,"room":0,"title":"Service | 2024 | Lv 2","pos":[-957.0,217,112.0],"scale":4.1554,"center":[-0.0149,0.4937,-0.4661]},{"id":20,"room":0,"title":"Service | 2024 | Lv 3","pos":[-899.0,217,112.0],"scale":4.1554,"center":[-0.0149,0.4937,-0.4661]},{"id":21,"room":0,"title":"Service | 2024 | Lv 4","pos":[-841.0,217,112.0],"scale":4.1554,"center":[-0.0149,0.4937,-0.4661]},{"id":22,"room":0,"title":"Service | 2024 | Lv 5","pos":[-783.0,217,112.0],"scale":4.1554,"center":[-0.0149,0.4937,-0.4661]},{"id":23,"room":0,"title":"Service | 2024 | Lv 6","pos":[-725.0,217,112.0],"scale":4.1554,"center":[-0.0149,0.4937,-0.4661]},{"id":24,"room":0,"title":"Service | 2025 | Lv 1","pos":[-667.0,217,112.0],"scale":3.8472,"center":[0.0,-0.0,0.0]},{"id":25,"room":0,"title":"Service | 2025 | Lv 2","pos":[-609.0,217,112.0],"scale":3.8472,"center":[0.0,-0.0,0.0]},{"id":26,"room":0,"title":"Service | 2025 | Lv 3","pos":[-551.0,217,112.0],"scale":3.8439,"center":[-0.0758,-0.0,-0.0676]},{"id":27,"room":0,"title":"Service | 2025 | Lv 4","pos":[-493.0,217,112.0],"scale":3.8439,"center":[-0.0758,-0.0,-0.0676]},{"id":28,"room":0,"title":"Service | 2025 | Lv 5","pos":[-435.0,217,112.0],"scale":3.8439,"center":[-0.0758,-0.0,-0.0676]},{"id":29,"room":0,"title":"Service | 2025 | Lv 6","pos":[-377.0,217,112.0],"scale":3.8439,"center":[-0.0758,-0.0,-0.0676]},{"id":30,"room":0,"title":"Service | 2026 | Lv 1","pos":[-319.0,217,112.0],"scale":4.6408,"center":[0.0599,-0.0,-0.08]},{"id":31,"room":0,"title":"Service | 2026 | Lv 2","pos":[-261.0,217,112.0],"scale":4.6408,"center":[0.0599,-0.0,-0.08]},{"id":32,"room":0,"title":"Service | 2026 | Lv 3","pos":[-957.0,217,169.0],"scale":4.6408,"center":[0.0599,-0.0,-0.08]},{"id":33,"room":0,"title":"Service | 2026 | Lv 4","pos":[-899.0,217,169.0],"scale":4.6408,"center":[0.0599,-0.0,-0.08]},{"id":34,"room":0,"title":"Service | 2026 | Lv 5","pos":[-841.0,217,169.0],"scale":4.6408,"center":[0.0599,-0.0,-0.08]},{"id":35,"room":0,"title":"Service | 2026 | Lv 6","pos":[-783.0,217,169.0],"scale":4.6408,"center":[0.0599,-0.0,-0.08]},{"id":36,"room":0,"title":"Service | 2027 | Lv 1","pos":[-725.0,217,169.0],"scale":4.786,"center":[-0.0018,0.1617,-0.1306]},{"id":37,"room":0,"title":"Service | 2027 | Lv 2","pos":[-667.0,217,169.0],"scale":4.786,"center":[-0.0018,0.1617,-0.1306]},{"id":38,"room":0,"title":"Service | 2027 | Lv 3","pos":[-609.0,217,169.0],"scale":4.786,"center":[-0.0018,0.1617,-0.1306]},{"id":39,"room":0,"title":"Service | 2027 | Lv 4","pos":[-551.0,217,169.0],"scale":4.786,"center":[-0.0018,0.1617,-0.1306]},{"id":40,"room":0,"title":"Service | 2027 | Lv 5","pos":[-493.0,217,169.0],"scale":4.786,"center":[-0.0018,0.1617,-0.1306]},{"id":41,"room":0,"title":"Service | 2027 | Lv 6","pos":[-435.0,217,169.0],"scale":4.786,"center":[-0.0018,0.1617,-0.1306]},{"id":42,"room":1,"title":"Service | 2015 | Lv 1","pos":[261.0,217,55.0],"scale":4.332,"center":[0.0,-0.0,-0.0]},{"id":43,"room":1,"title":"Service | 2015 | Lv 2","pos":[319.0,217,55.0],"scale":4.332,"center":[0.0,-0.0,-0.0]},{"id":44,"room":1,"title":"Service | 2016 | Lv 1","pos":[377.0,217,55.0],"scale":4.5824,"center":[0.0,-0.0,-0.0]},{"id":45,"room":1,"title":"Service | 2016 | Lv 2","pos":[435.0,217,55.0],"scale":4.5824,"center":[0.0,-0.0,-0.0]},{"id":46,"room":1,"title":"Service | 2016 | Lv 3","pos":[493.0,217,55.0],"scale":4.5824,"center":[0.0,-0.0,-0.0]},{"id":47,"room":1,"title":"Service | 2016 | Lv 4","pos":[551.0,217,55.0],"scale":4.5824,"center":[0.0,-0.0,-0.0]},{"id":48,"room":1,"title":"Service | 2016 | Lv 5","pos":[609.0,217,55.0],"scale":4.5824,"center":[0.0,-0.0,-0.0]},{"id":49,"room":1,"title":"Service | 2016 | Lv 6","pos":[667.0,217,55.0],"scale":4.5824,"center":[0.0,-0.0,-0.0]},{"id":50,"room":1,"title":"Service | 2017 | Lv 1","pos":[725.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":51,"room":1,"title":"Service | 2017 | Lv 2","pos":[783.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":52,"room":1,"title":"Service | 2017 | Lv 3","pos":[841.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":53,"room":1,"title":"Service | 2017 | Lv 4","pos":[899.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":54,"room":1,"title":"Service | 2017 | Lv 5","pos":[957.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":55,"room":1,"title":"Service | 2017 | Lv 6","pos":[1015.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":56,"room":1,"title":"Service | 2017 | Lv 7","pos":[1073.0,217,55.0],"scale":4.3097,"center":[0.0,-0.0,0.0]},{"id":57,"room":1,"title":"Service | 2018 | Lv 1","pos":[1131.0,217,55.0],"scale":3.7925,"center":[0.0,-0.0,0.0]},{"id":58,"room":1,"title":"Service | 2018 | Lv 2","pos":[261.0,217,112.0],"scale":3.7925,"center":[0.0,-0.0,0.0]},{"id":59,"room":1,"title":"Service | 2018 | Lv 3","pos":[319.0,217,112.0],"scale":3.7925,"center":[0.0,-0.0,0.0]},{"id":60,"room":1,"title":"Service | 2018 | Lv 4","pos":[377.0,217,112.0],"scale":3.7925,"center":[0.0,-0.0,0.0]},{"id":61,"room":1,"title":"Service | 2018 | Lv 5","pos":[435.0,217,112.0],"scale":3.7925,"center":[0.0,-0.0,0.0]},{"id":62,"room":1,"title":"Service | 2018 | Lv 6","pos":[493.0,217,112.0],"scale":3.7925,"center":[0.0,-0.0,0.0]},{"id":63,"room":1,"title":"Service | 2019 | Lv 1","pos":[551.0,217,112.0],"scale":4.6829,"center":[-0.0,-0.0,0.0]},{"id":64,"room":1,"title":"Service | 2019 | Lv 2","pos":[609.0,217,112.0],"scale":4.6829,"center":[-0.0,-0.0,0.0]},{"id":65,"room":1,"title":"Service | 2019 | Lv 3","pos":[667.0,217,112.0],"scale":4.6829,"center":[-0.0,-0.0,0.0]},{"id":66,"room":1,"title":"Service | 2019 | Lv 4","pos":[725.0,217,112.0],"scale":4.6829,"center":[-0.0,-0.0,0.0]},{"id":67,"room":1,"title":"Service | 2019 | Lv 5","pos":[783.0,217,112.0],"scale":4.6829,"center":[-0.0,-0.0,0.0]},{"id":68,"room":1,"title":"Service | 2019 | Lv 6","pos":[841.0,217,112.0],"scale":4.6829,"center":[-0.0,-0.0,0.0]},{"id":69,"room":1,"title":"Service | 2020 | Lv 1","pos":[899.0,217,112.0],"scale":4.0229,"center":[0.0,-0.0,0.0]},{"id":70,"room":1,"title":"Service | 2020 | Lv 2","pos":[957.0,217,112.0],"scale":4.0229,"center":[0.0,-0.0,0.0]},{"id":71,"room":1,"title":"Service | 2020 | Lv 3","pos":[1015.0,217,112.0],"scale":4.0229,"center":[0.0,-0.0,0.0]},{"id":72,"room":1,"title":"Service | 2020 | Lv 4","pos":[1073.0,217,112.0],"scale":4.0229,"center":[0.0,-0.0,0.0]},{"id":73,"room":1,"title":"Service | 2020 | Lv 5","pos":[1131.0,217,112.0],"scale":4.0229,"center":[0.0,-0.0,0.0]},{"id":74,"room":1,"title":"Service | 2020 | Lv 6","pos":[696.0,217,169.0],"scale":4.0229,"center":[0.0,-0.0,0.0]},{"id":75,"room":2,"title":"Cologne 2015 Trophy Champion","pos":[-1131.0,730,83.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":76,"room":2,"title":"Cologne 2015 Trophy Finalist","pos":[-1073.0,730,83.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":77,"room":2,"title":"Cologne 2015 Trophy Top 8","pos":[-1015.0,730,83.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":78,"room":2,"title":"Cologne 2015 Trophy Top 4","pos":[-957.0,730,83.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":79,"room":2,"title":"Cologne Trophy Champion","pos":[-899.0,730,83.5],"scale":5.3058,"center":[0.0,0.0,0.0]},{"id":80,"room":2,"title":"Cologne Trophy Finalist","pos":[-841.0,730,83.5],"scale":5.3058,"center":[0.0,0.0,0.0]},{"id":81,"room":2,"title":"Cologne Trophy Top 8","pos":[-783.0,730,83.5],"scale":5.3058,"center":[0.0,0.0,0.0]},{"id":82,"room":2,"title":"Cologne Trophy Top 4","pos":[-725.0,730,83.5],"scale":5.3058,"center":[0.0,0.0,0.0]},{"id":83,"room":2,"title":"Dhw 2014 Champion","pos":[-667.0,730,83.5],"scale":3.1162,"center":[0.0871,-0.0116,0.1201]},{"id":84,"room":2,"title":"Dhw 2014 Finalist","pos":[-609.0,730,83.5],"scale":3.1162,"center":[0.0871,-0.0116,0.1201]},{"id":85,"room":2,"title":"Dhw 2014 Top 8","pos":[-551.0,730,83.5],"scale":3.1162,"center":[0.0871,-0.0116,0.1201]},{"id":86,"room":2,"title":"Dhw 2014 Top 4","pos":[-493.0,730,83.5],"scale":3.1162,"center":[0.0871,-0.0116,0.1201]},{"id":87,"room":2,"title":"Dreamhack Trophy Champion","pos":[-435.0,730,83.5],"scale":3.6296,"center":[0.0,-0.0,0.0]},{"id":88,"room":2,"title":"Dreamhack Trophy Finalist","pos":[-377.0,730,83.5],"scale":3.6296,"center":[0.0,-0.0,0.0]},{"id":89,"room":2,"title":"Dreamhack Trophy Top 8","pos":[-319.0,730,83.5],"scale":3.6296,"center":[0.0,-0.0,0.0]},{"id":90,"room":2,"title":"Dreamhack Trophy Top 4","pos":[-261.0,730,83.5],"scale":3.6296,"center":[0.0,-0.0,0.0]},{"id":91,"room":2,"title":"Katowice2015 Trophy Champion","pos":[-1015.0,730,140.5],"scale":4.6446,"center":[0.0,-0.0,0.0]},{"id":92,"room":2,"title":"Katowice2015 Trophy Finalist","pos":[-957.0,730,140.5],"scale":4.6446,"center":[0.0,-0.0,0.0]},{"id":93,"room":2,"title":"Katowice2015 Trophy Top 8","pos":[-899.0,730,140.5],"scale":4.6446,"center":[0.0,-0.0,0.0]},{"id":94,"room":2,"title":"Katowice2015 Trophy Top 4","pos":[-841.0,730,140.5],"scale":4.6446,"center":[0.0,-0.0,0.0]},{"id":95,"room":2,"title":"Katowice Trophy Champion","pos":[-783.0,730,140.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":96,"room":2,"title":"Katowice Trophy Finalist","pos":[-725.0,730,140.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":97,"room":2,"title":"Katowice Trophy Top 8","pos":[-667.0,730,140.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":98,"room":2,"title":"Katowice Trophy Top 4","pos":[-609.0,730,140.5],"scale":5.4463,"center":[0.0,0.0,0.0]},{"id":99,"room":2,"title":"CS2 | Champions","pos":[-551.0,730,140.5],"scale":4.2874,"center":[-0.0252,0.0,0.6683]},{"id":100,"room":2,"title":"CS2 | Finalists","pos":[-493.0,730,140.5],"scale":4.2874,"center":[-0.0252,0.0,0.6683]},{"id":101,"room":2,"title":"Trophy Majors","pos":[-435.0,730,140.5],"scale":4.2409,"center":[0.0,0.0,0.0]},{"id":102,"room":2,"title":"Trophy Majors Finalists","pos":[-377.0,730,140.5],"scale":4.2409,"center":[0.0,0.0,0.0]},{"id":103,"room":3,"title":"Austin 2025 | Bronze","pos":[261.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":104,"room":3,"title":"Austin 2025 | Silver","pos":[319.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":105,"room":3,"title":"Austin 2025 | Gold","pos":[377.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":106,"room":3,"title":"Austin 2025 | Diamond","pos":[435.0,730,55.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":107,"room":3,"title":"Blast Pick Em 2023 Bronze","pos":[493.0,730,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":108,"room":3,"title":"Blast Pick Em 2023 Silver","pos":[551.0,730,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":109,"room":3,"title":"Blast Pick Em 2023 Gold","pos":[609.0,730,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":110,"room":3,"title":"Blast Pick Em 2023 Diamond","pos":[667.0,730,55.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":111,"room":3,"title":"Budapest 2025 | Bronze","pos":[725.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":112,"room":3,"title":"Budapest 2025 | Silver","pos":[783.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":113,"room":3,"title":"Budapest 2025 | Gold","pos":[841.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":114,"room":3,"title":"Budapest 2025 | Diamond","pos":[899.0,730,55.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":115,"room":3,"title":"Cologne 2026 | Bronze","pos":[957.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":116,"room":3,"title":"Cologne 2026 | Silver","pos":[1015.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":117,"room":3,"title":"Cologne 2026 | Gold","pos":[1073.0,730,55.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":118,"room":3,"title":"Cologne 2026 | Diamond","pos":[1131.0,730,55.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":119,"room":3,"title":"IEM Pick Em 2022 Bronze","pos":[261.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":120,"room":3,"title":"IEM Pick Em 2022 Silver","pos":[319.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":121,"room":3,"title":"IEM Pick Em 2022 Gold","pos":[377.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":122,"room":3,"title":"IEM Pick Em 2022 Diamond","pos":[435.0,730,112.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":123,"room":3,"title":"PGL Pick Em 2021 Bronze","pos":[493.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":124,"room":3,"title":"PGL Pick Em 2021 Silver","pos":[551.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":125,"room":3,"title":"PGL Pick Em 2021 Gold","pos":[609.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":126,"room":3,"title":"PGL Pick Em 2021 Diamond","pos":[667.0,730,112.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":127,"room":3,"title":"PGL Pick Em 2022 Bronze","pos":[725.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":128,"room":3,"title":"PGL Pick Em 2022 Silver","pos":[783.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":129,"room":3,"title":"PGL Pick Em 2022 Gold","pos":[841.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":130,"room":3,"title":"PGL Pick Em 2022 Diamond","pos":[899.0,730,112.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":131,"room":3,"title":"PGL Pick Em 2024 Bronze","pos":[957.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":132,"room":3,"title":"PGL Pick Em 2024 Silver","pos":[1015.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":133,"room":3,"title":"PGL Pick Em 2024 Gold","pos":[1073.0,730,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":134,"room":3,"title":"PGL Pick Em 2024 Diamond","pos":[1131.0,730,112.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":135,"room":3,"title":"Premier S1","pos":[348.0,730,169.0],"scale":3.2289,"center":[0.0,0.0,0.0]},{"id":136,"room":3,"title":"Premier S2","pos":[406.0,730,169.0],"scale":3.2289,"center":[0.0,0.0,0.0]},{"id":137,"room":3,"title":"Premier S3","pos":[464.0,730,169.0],"scale":3.2289,"center":[0.0,-0.0075,0.0]},{"id":138,"room":3,"title":"Premier S4","pos":[522.0,730,169.0],"scale":3.2289,"center":[0.0,-0.0142,0.0]},{"id":139,"room":3,"title":"Premier S5","pos":[580.0,730,169.0],"scale":3.2289,"center":[0.0,-0.0056,0.0]},{"id":140,"room":3,"title":"Shanghai 2024 Bronze","pos":[638.0,730,169.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":141,"room":3,"title":"Shanghai 2024 Silver","pos":[696.0,730,169.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":142,"room":3,"title":"Shanghai 2024 Gold","pos":[754.0,730,169.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":143,"room":3,"title":"Shanghai 2024 Diamond","pos":[812.0,730,169.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":144,"room":3,"title":"Singapore 2026 | Bronze","pos":[870.0,730,169.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":145,"room":3,"title":"Singapore 2026 | Silver","pos":[928.0,730,169.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":146,"room":3,"title":"Singapore 2026 | Gold","pos":[986.0,730,169.0],"scale":5.6625,"center":[0.0,0.0,0.0]},{"id":147,"room":3,"title":"Singapore 2026 | Diamond","pos":[1044.0,730,169.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":148,"room":4,"title":"Bloodhound Bronze","pos":[-1131.0,1243,55.0],"scale":4.2306,"center":[0.0,-0.0,0.0]},{"id":149,"room":4,"title":"Bloodhound Silver","pos":[-1073.0,1243,55.0],"scale":4.2306,"center":[0.0,-0.0,-0.0]},{"id":150,"room":4,"title":"Bloodhound Gold","pos":[-1015.0,1243,55.0],"scale":4.2306,"center":[0.0,-0.0,0.0]},{"id":151,"room":4,"title":"Bravo Bronze","pos":[-957.0,1243,55.0],"scale":5.2698,"center":[0.0,-0.0,0.0]},{"id":152,"room":4,"title":"Bravo Silver","pos":[-899.0,1243,55.0],"scale":5.2697,"center":[0.0,-0.0,-0.0]},{"id":153,"room":4,"title":"Bravo Gold","pos":[-841.0,1243,55.0],"scale":5.2813,"center":[0.0,-0.0,-0.0]},{"id":154,"room":4,"title":"Breakout Bronze","pos":[-783.0,1243,55.0],"scale":5.4977,"center":[0.0,0.0,0.0]},{"id":155,"room":4,"title":"Breakout Silver","pos":[-725.0,1243,55.0],"scale":5.4977,"center":[0.0,0.0,0.0]},{"id":156,"room":4,"title":"Breakout Gold","pos":[-667.0,1243,55.0],"scale":5.4977,"center":[0.0,0.0,0.0]},{"id":157,"room":4,"title":"Broken Fang Bronze","pos":[-609.0,1243,55.0],"scale":5.2567,"center":[0.0,-0.0,0.0]},{"id":158,"room":4,"title":"Broken Fang Silver","pos":[-551.0,1243,55.0],"scale":5.2567,"center":[0.0,-0.0,0.0]},{"id":159,"room":4,"title":"Broken Fang Gold","pos":[-493.0,1243,55.0],"scale":5.2567,"center":[0.0,-0.0,0.0]},{"id":160,"room":4,"title":"Broken Fang Platinum","pos":[-435.0,1243,55.0],"scale":5.2567,"center":[0.0,-0.0,0.0]},{"id":161,"room":4,"title":"Riptide Bronze","pos":[-377.0,1243,55.0],"scale":4.8067,"center":[0.0,0.0,0.0]},{"id":162,"room":4,"title":"Riptide Silver","pos":[-319.0,1243,55.0],"scale":4.8067,"center":[0.0,0.0,0.0]},{"id":163,"room":4,"title":"Riptide Gold","pos":[-261.0,1243,55.0],"scale":4.8067,"center":[0.0,0.0,0.0]},{"id":164,"room":4,"title":"Riptide Platinum","pos":[-1131.0,1243,112.0],"scale":4.8067,"center":[0.0,0.0,0.0]},{"id":165,"room":4,"title":"Wildfire Bronze","pos":[-1073.0,1243,112.0],"scale":5.2698,"center":[0.0,-0.0,0.0]},{"id":166,"room":4,"title":"Wildfire Silver","pos":[-1015.0,1243,112.0],"scale":5.2697,"center":[0.0,-0.0,0.0]},{"id":167,"room":4,"title":"Wildfire Gold","pos":[-957.0,1243,112.0],"scale":5.2813,"center":[0.0,-0.0,0.0]},{"id":168,"room":4,"title":"Hydra Bronze","pos":[-899.0,1243,112.0],"scale":5.2813,"center":[0.0,0.0,0.0]},{"id":169,"room":4,"title":"Hydra Silver","pos":[-841.0,1243,112.0],"scale":5.2813,"center":[0.0,0.0,0.0]},{"id":170,"room":4,"title":"Hydra Gold","pos":[-783.0,1243,112.0],"scale":5.2813,"center":[0.0,0.0,0.0]},{"id":171,"room":4,"title":"Hydra Platinum","pos":[-725.0,1243,112.0],"scale":5.2813,"center":[0.0,0.0,0.0]},{"id":172,"room":4,"title":"Shattered Web Bronze","pos":[-667.0,1243,112.0],"scale":5.8682,"center":[0.0,-0.0,0.0]},{"id":173,"room":4,"title":"Shattered Web Silver","pos":[-609.0,1243,112.0],"scale":5.8682,"center":[0.0,-0.0,0.0]},{"id":174,"room":4,"title":"Shattered Web Gold","pos":[-551.0,1243,112.0],"scale":5.8682,"center":[0.0,-0.0,0.0]},{"id":175,"room":4,"title":"Shattered Web Platinum","pos":[-493.0,1243,112.0],"scale":5.8682,"center":[0.0,-0.0,0.0]},{"id":176,"room":4,"title":"Payback Bronze","pos":[-435.0,1243,112.0],"scale":5.2698,"center":[0.0,-0.0,0.0]},{"id":177,"room":4,"title":"Payback Silver","pos":[-377.0,1243,112.0],"scale":5.2697,"center":[0.0,-0.0,0.0]},{"id":178,"room":4,"title":"Payback Gold","pos":[-319.0,1243,112.0],"scale":5.2813,"center":[0.0,-0.0,-0.0]},{"id":179,"room":4,"title":"Phoenix Bronze","pos":[-261.0,1243,112.0],"scale":5.2698,"center":[0.0,-0.0,-0.0]},{"id":180,"room":4,"title":"Phoenix Silver","pos":[-812.0,1243,169.0],"scale":5.2697,"center":[0.0,-0.0,0.0]},{"id":181,"room":4,"title":"Phoenix Gold","pos":[-754.0,1243,169.0],"scale":5.2813,"center":[0.0,-0.0,0.0]},{"id":182,"room":4,"title":"Vanguard Bronze","pos":[-696.0,1243,169.0],"scale":3.1962,"center":[0.0,-0.0,0.0]},{"id":183,"room":4,"title":"Vanguard Silver","pos":[-638.0,1243,169.0],"scale":3.1962,"center":[0.0,-0.0,0.0]},{"id":184,"room":4,"title":"Vanguard Gold","pos":[-580.0,1243,169.0],"scale":3.1962,"center":[0.0,0.0,0.0]},{"id":185,"room":5,"title":"Pin | Aces High","pos":[261.0,1243,55.0],"scale":3.8747,"center":[0.0,-0.0,0.0]},{"id":186,"room":5,"title":"Pin | Baggage","pos":[319.0,1243,55.0],"scale":4.8715,"center":[0.0,0.0,0.0]},{"id":187,"room":5,"title":"Pin | Bloodhound","pos":[377.0,1243,55.0],"scale":4.7668,"center":[0.0,0.0,0.0]},{"id":188,"room":5,"title":"Pin | Bravo","pos":[435.0,1243,55.0],"scale":4.9175,"center":[-0.0,-0.0,0.0]},{"id":189,"room":5,"title":"Pin | Brigadier General","pos":[493.0,1243,55.0],"scale":4.4482,"center":[0.0,0.0,0.0]},{"id":190,"room":5,"title":"Pin | Cache","pos":[551.0,1243,55.0],"scale":4.8829,"center":[0.0,-0.0,0.0]},{"id":191,"room":5,"title":"Pin | Canals","pos":[609.0,1243,55.0],"scale":4.989,"center":[0.0,0.0,0.0]},{"id":192,"room":5,"title":"Pin | Chroma","pos":[667.0,1243,55.0],"scale":4.5264,"center":[0.0,-0.0,0.0]},{"id":193,"room":5,"title":"Pin | Cobblestone","pos":[725.0,1243,55.0],"scale":5.4168,"center":[-0.0,0.0,0.0]},{"id":194,"room":5,"title":"Pin | Death Sentence","pos":[783.0,1243,55.0],"scale":4.9348,"center":[0.0,0.0,0.0]},{"id":195,"room":5,"title":"Pin | Dust2","pos":[841.0,1243,55.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":196,"room":5,"title":"Pin | Easy Peasy","pos":[899.0,1243,55.0],"scale":4.9634,"center":[-0.0,0.0,0.0]},{"id":197,"room":5,"title":"Pin | Guardian","pos":[957.0,1243,55.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":198,"room":5,"title":"Pin | Guardian 2","pos":[1015.0,1243,55.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":199,"room":5,"title":"Pin | Guardian 3","pos":[1073.0,1243,55.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":200,"room":5,"title":"Pin | Guardianelite","pos":[1131.0,1243,55.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":201,"room":5,"title":"Pin | Howl","pos":[261.0,1243,112.0],"scale":4.4633,"center":[0.0,0.0,-0.0]},{"id":202,"room":5,"title":"Pin | Hydra","pos":[319.0,1243,112.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":203,"room":5,"title":"Pin | Inferno","pos":[377.0,1243,112.0],"scale":5.132,"center":[0.0,0.0,0.0]},{"id":204,"room":5,"title":"Pin | Inferno 2","pos":[435.0,1243,112.0],"scale":5.132,"center":[0.0,0.0,0.0]},{"id":205,"room":5,"title":"Pin | Italy","pos":[493.0,1243,112.0],"scale":4.9591,"center":[0.0,0.0,0.0]},{"id":206,"room":5,"title":"Pin | Militia","pos":[551.0,1243,112.0],"scale":4.9786,"center":[0.0,0.0,0.0]},{"id":207,"room":5,"title":"Pin | Mirage","pos":[609.0,1243,112.0],"scale":4.5264,"center":[0.0,-0.0,0.0]},{"id":208,"room":5,"title":"Pin | Nuke","pos":[667.0,1243,112.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":209,"room":5,"title":"Pin | Office","pos":[725.0,1243,112.0],"scale":4.9102,"center":[0.0,0.0,0.0]},{"id":210,"room":5,"title":"Pin | Overpass","pos":[783.0,1243,112.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":211,"room":5,"title":"Pin | Phoenix","pos":[841.0,1243,112.0],"scale":4.9306,"center":[0.0,-0.0,0.0]},{"id":212,"room":5,"title":"Pin | Tactics","pos":[899.0,1243,112.0],"scale":4.8338,"center":[0.0,-0.0,0.0]},{"id":213,"room":5,"title":"Pin | Train","pos":[957.0,1243,112.0],"scale":4.9164,"center":[0.0,0.0,0.0]},{"id":214,"room":5,"title":"Pin | Valeria","pos":[1015.0,1243,112.0],"scale":4.8984,"center":[0.0,0.0,0.0]},{"id":215,"room":5,"title":"Pin | Victory","pos":[1073.0,1243,112.0],"scale":4.906,"center":[0.0,0.0,0.0]},{"id":216,"room":5,"title":"Pin | Welcome To The Clutch","pos":[1131.0,1243,112.0],"scale":4.0673,"center":[0.0,-0.0,-0.0]},{"id":217,"room":5,"title":"Pin | Wildfire","pos":[696.0,1243,169.0],"scale":4.9787,"center":[0.0,0.0,0.0]},{"id":218,"room":6,"title":"Map | Abbey","pos":[-1131.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":219,"room":6,"title":"Map | Agency","pos":[-1073.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":220,"room":6,"title":"Map | Ali","pos":[-1015.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":221,"room":6,"title":"Map | Anubis","pos":[-957.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":222,"room":6,"title":"Map | Apollo","pos":[-899.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":223,"room":6,"title":"Map | Backalley","pos":[-841.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":224,"room":6,"title":"Map | Basalt","pos":[-783.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":225,"room":6,"title":"Map | Bazaar","pos":[-725.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":226,"room":6,"title":"Map | Biome","pos":[-667.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":227,"room":6,"title":"Map | Blackgold","pos":[-609.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":228,"room":6,"title":"Map | Blagai","pos":[-551.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":229,"room":6,"title":"Map | Boyard","pos":[-493.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,-0.0]},{"id":230,"room":6,"title":"Map | Breach","pos":[-435.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":231,"room":6,"title":"Map | Cache","pos":[-377.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":232,"room":6,"title":"Map | Calavera","pos":[-319.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":233,"room":6,"title":"Map | Castle","pos":[-261.0,1756,55.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":234,"room":6,"title":"Map | Chalice","pos":[-1131.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,-0.0]},{"id":235,"room":6,"title":"Map | Chinatown","pos":[-1073.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":236,"room":6,"title":"Map | Chlorine","pos":[-1015.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":237,"room":6,"title":"Map | Climb","pos":[-957.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":238,"room":6,"title":"Map | Coast","pos":[-899.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":239,"room":6,"title":"Map | County","pos":[-841.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":240,"room":6,"title":"Map | Crete","pos":[-783.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":241,"room":6,"title":"Map | Cruise","pos":[-725.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":242,"room":6,"title":"Map | Downtown","pos":[-667.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":243,"room":6,"title":"Map | Elysion","pos":[-609.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":244,"room":6,"title":"Map | Ember","pos":[-551.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":245,"room":6,"title":"Map | Empire","pos":[-493.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":246,"room":6,"title":"Map | Engage","pos":[-435.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":247,"room":6,"title":"Map | Extraction","pos":[-377.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":248,"room":6,"title":"Map | Facade","pos":[-319.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":249,"room":6,"title":"Map | Favela","pos":[-261.0,1756,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":250,"room":6,"title":"Map | Frostbite","pos":[-986.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":251,"room":6,"title":"Map | Grind","pos":[-928.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":252,"room":6,"title":"Map | Guard","pos":[-870.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":253,"room":6,"title":"Map | Gwalior","pos":[-812.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":254,"room":6,"title":"Map | Hive","pos":[-754.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":255,"room":6,"title":"Map | Insertion","pos":[-696.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":256,"room":6,"title":"Map | Insertion2","pos":[-638.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":257,"room":6,"title":"Map | Iris","pos":[-580.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":258,"room":6,"title":"Map | Jungle","pos":[-522.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":259,"room":6,"title":"Map | Library","pos":[-464.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":260,"room":6,"title":"Map | Log","pos":[-406.0,1756,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":261,"room":7,"title":"Map | Marquis","pos":[261.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":262,"room":7,"title":"Map | Mikla","pos":[319.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":263,"room":7,"title":"Map | Mist","pos":[377.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":264,"room":7,"title":"Map | Mocha","pos":[435.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":265,"room":7,"title":"Map | Motel","pos":[493.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":266,"room":7,"title":"Map | Museum","pos":[551.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":267,"room":7,"title":"Map | Mutiny","pos":[609.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":268,"room":7,"title":"Map | Overgrown","pos":[667.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":269,"room":7,"title":"Map | Pitstop","pos":[725.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":270,"room":7,"title":"Map | Prime","pos":[783.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":271,"room":7,"title":"Map | Rails","pos":[841.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":272,"room":7,"title":"Map | Ravine","pos":[899.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":273,"room":7,"title":"Map | Resort","pos":[957.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":274,"room":7,"title":"Map | Royal","pos":[1015.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":275,"room":7,"title":"Map | Ruby","pos":[1073.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":276,"room":7,"title":"Map | Ruins","pos":[1131.0,1756,83.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":277,"room":7,"title":"Map | Rush","pos":[319.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":278,"room":7,"title":"Map | Santorini","pos":[377.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":279,"room":7,"title":"Map | Seaside","pos":[435.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":280,"room":7,"title":"Map | Season","pos":[493.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":281,"room":7,"title":"Map | Siege","pos":[551.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":282,"room":7,"title":"Map | Studio","pos":[609.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":283,"room":7,"title":"Map | Subzero","pos":[667.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":284,"room":7,"title":"Map | Swamp","pos":[725.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":285,"room":7,"title":"Map | Thunder","pos":[783.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":286,"room":7,"title":"Map | Tulip","pos":[841.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":287,"room":7,"title":"Map | Tuscan","pos":[899.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":288,"room":7,"title":"Map | Vineyard","pos":[957.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":289,"room":7,"title":"Map | Workout","pos":[1015.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":290,"room":7,"title":"Map | Zoo","pos":[1073.0,1756,140.5],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":291,"room":8,"title":"Atlanta Pick Em 2017 Bronze","pos":[-1131.0,2269,55.0],"scale":5.3214,"center":[0.0,0.0,-0.0]},{"id":292,"room":8,"title":"Atlanta Pick Em 2017 Silver","pos":[-1073.0,2269,55.0],"scale":5.3214,"center":[0.0,0.0,-0.0]},{"id":293,"room":8,"title":"Atlanta Pick Em 2017 Gold","pos":[-1015.0,2269,55.0],"scale":5.3214,"center":[0.0,0.0,-0.0]},{"id":294,"room":8,"title":"Boston Pick Em 2018 Bronze","pos":[-957.0,2269,55.0],"scale":5.3214,"center":[0.0,0.0,-0.0]},{"id":295,"room":8,"title":"Boston Pick Em 2018 Silver","pos":[-899.0,2269,55.0],"scale":5.3214,"center":[0.0,0.0,-0.0]},{"id":296,"room":8,"title":"Boston Pick Em 2018 Gold","pos":[-841.0,2269,55.0],"scale":5.3214,"center":[0.0,0.0,-0.0]},{"id":297,"room":8,"title":"Cluj Pick Em 2015 Bronze","pos":[-783.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":298,"room":8,"title":"Cluj Pick Em 2015 Silver","pos":[-725.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":299,"room":8,"title":"Cluj Pick Em 2015 Gold","pos":[-667.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":300,"room":8,"title":"Cologne Pick Em 2015 Bronze","pos":[-609.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":301,"room":8,"title":"Cologne Pick Em 2015 Silver","pos":[-551.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":302,"room":8,"title":"Cologne Pick Em 2015 Gold","pos":[-493.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":303,"room":8,"title":"Cologne Pick Em 2016 Bronze","pos":[-435.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":304,"room":8,"title":"Cologne Pick Em 2016 Silver","pos":[-377.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":305,"room":8,"title":"Cologne Pick Em 2016 Gold","pos":[-319.0,2269,55.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":306,"room":8,"title":"Dhw 2014 Pick Em Bronze","pos":[-261.0,2269,55.0],"scale":4.75,"center":[0.0,-0.0163,0.0296]},{"id":307,"room":8,"title":"Dhw 2014 Pick Em Silver","pos":[-1131.0,2269,112.0],"scale":4.75,"center":[0.0,-0.0163,0.0296]},{"id":308,"room":8,"title":"Dhw 2014 Pick Em Gold","pos":[-1073.0,2269,112.0],"scale":4.75,"center":[0.0,-0.0201,0.0296]},{"id":309,"room":8,"title":"Kat 2015 Pick Em Bronze","pos":[-1015.0,2269,112.0],"scale":4.413,"center":[0.0,0.0,0.0]},{"id":310,"room":8,"title":"Kat 2015 Pick Em Silver","pos":[-957.0,2269,112.0],"scale":4.413,"center":[0.0,0.0,0.0]},{"id":311,"room":8,"title":"Kat 2015 Pick Em Gold","pos":[-899.0,2269,112.0],"scale":4.413,"center":[0.0,0.0,0.0]},{"id":312,"room":8,"title":"Katowice Pick Em 2019 Bronze","pos":[-841.0,2269,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":313,"room":8,"title":"Katowice Pick Em 2019 Silver","pos":[-783.0,2269,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":314,"room":8,"title":"Katowice Pick Em 2019 Gold","pos":[-725.0,2269,112.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":315,"room":8,"title":"Katowice Pick Em 2019 Diamond","pos":[-667.0,2269,112.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":316,"room":8,"title":"Krakow Pick Em 2017 Bronze","pos":[-609.0,2269,112.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":317,"room":8,"title":"Krakow Pick Em 2017 Silver","pos":[-551.0,2269,112.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":318,"room":8,"title":"Krakow Pick Em 2017 Gold","pos":[-493.0,2269,112.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":319,"room":8,"title":"London Pick Em 2018 Bronze","pos":[-435.0,2269,112.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":320,"room":8,"title":"London Pick Em 2018 Silver","pos":[-377.0,2269,112.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":321,"room":8,"title":"London Pick Em 2018 Gold","pos":[-319.0,2269,112.0],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":322,"room":8,"title":"MLG Pick Em 2016 Bronze","pos":[-261.0,2269,112.0],"scale":5.4087,"center":[0.0,0.0,0.0]},{"id":323,"room":8,"title":"MLG Pick Em 2016 Silver","pos":[-841.0,2269,169.0],"scale":5.4087,"center":[0.0,0.0,0.0]},{"id":324,"room":8,"title":"MLG Pick Em 2016 Gold","pos":[-783.0,2269,169.0],"scale":5.4087,"center":[0.0,0.0,0.0]},{"id":325,"room":8,"title":"Starladder Pick Em 2019 Bronze","pos":[-725.0,2269,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":326,"room":8,"title":"Starladder Pick Em 2019 Silver","pos":[-667.0,2269,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":327,"room":8,"title":"Starladder Pick Em 2019 Gold","pos":[-609.0,2269,169.0],"scale":5.6625,"center":[0.0,-0.0,0.0]},{"id":328,"room":8,"title":"Starladder Pick Em 2019 Diamond","pos":[-551.0,2269,169.0],"scale":5.6239,"center":[0.0,0.0,0.0]},{"id":329,"room":9,"title":"10 Year Coin","pos":[261.0,2269,83.5],"scale":5.2558,"center":[0.0,-0.0,0.0]},{"id":330,"room":9,"title":"5 Year Coin","pos":[319.0,2269,83.5],"scale":5.2558,"center":[0.0,-0.0,-0.0]},{"id":331,"room":9,"title":"Cluj Fantasy 2015 Bronze","pos":[377.0,2269,83.5],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":332,"room":9,"title":"Cluj Fantasy 2015 Silver","pos":[435.0,2269,83.5],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":333,"room":9,"title":"Cluj Fantasy 2015 Gold","pos":[493.0,2269,83.5],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":334,"room":9,"title":"Coin Anniversary 10 Year","pos":[551.0,2269,83.5],"scale":13.0819,"center":[0.0,-0.0,-0.0]},{"id":335,"room":9,"title":"Coin CS:GO","pos":[609.0,2269,83.5],"scale":5.1385,"center":[0.0,-0.0,0.0]},{"id":336,"room":9,"title":"Cologne Fantasy 2016 Bronze","pos":[667.0,2269,83.5],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":337,"room":9,"title":"Cologne Fantasy 2016 Silver","pos":[725.0,2269,83.5],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":338,"room":9,"title":"Cologne Fantasy 2016 Gold","pos":[783.0,2269,83.5],"scale":4.7206,"center":[0.0,-0.0,0.0]},{"id":339,"room":9,"title":"Cologne Prediction Bronze","pos":[841.0,2269,83.5],"scale":3.3965,"center":[0.0,-0.0,0.0]},{"id":340,"room":9,"title":"Cologne Prediction Silver","pos":[899.0,2269,83.5],"scale":3.3965,"center":[0.0,-0.0,0.0]},{"id":341,"room":9,"title":"Cologne Prediction Gold","pos":[957.0,2269,83.5],"scale":3.3965,"center":[0.0,-0.0,0.0]},{"id":342,"room":9,"title":"Cologne Prediction Plaque Bronze","pos":[1015.0,2269,83.5],"scale":6.8312,"center":[0.0,0.0,0.0]},{"id":343,"room":9,"title":"Cologne Prediction Plaque Silver","pos":[1073.0,2269,83.5],"scale":6.8312,"center":[0.0,0.0,0.0]},{"id":344,"room":9,"title":"Cologne Prediction Plaque Gold","pos":[1131.0,2269,83.5],"scale":6.8312,"center":[0.0,0.0,0.0]},{"id":345,"room":9,"title":"Cupcake 10 Year","pos":[580.0,2269,140.5],"scale":4.537,"center":[-0.0,-0.0,0.0]},{"id":346,"room":9,"title":"MLG Fantasy 2016 Bronze","pos":[638.0,2269,140.5],"scale":5.4087,"center":[0.0,0.0,0.0]},{"id":347,"room":9,"title":"MLG Fantasy 2016 Silver","pos":[696.0,2269,140.5],"scale":5.4087,"center":[0.0,0.0,0.0]},{"id":348,"room":9,"title":"MLG Fantasy 2016 Gold","pos":[754.0,2269,140.5],"scale":5.4087,"center":[0.0,0.0,0.0]},{"id":349,"room":9,"title":"Prime Badge","pos":[812.0,2269,140.5],"scale":4.8727,"center":[0.0,-0.0,-0.0]}],"kind":"museum","cfg":["bot_quota 0","bot_kick","mp_limitteams 0","mp_autoteambalance 0","mp_freezetime 0","mp_ignore_round_win_conditions 1","mp_respawn_on_death_t 1","mp_respawn_on_death_ct 1","mp_respawn_immunitytime 0","mp_roundtime 60","mp_buytime 0","mp_warmup_end"]};
const now=()=>Instance.GetGameTime();
const V=(x=0,y=0,z=0)=>({x,y,z});
const A=(yaw=90,pitch=0,roll=0)=>({pitch,yaw,roll});
const vec=xyz=>V(...xyz);
const speed=v=>Math.hypot(v.x,v.y);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
const cycle=(n,len)=>(n%len+len)%len;
const pad=(n,k=2)=>('0000'+n).slice(-k);
const find=name=>Entities.FindByName(name)[0];
const live=p=>p?.IsValid()&&p.IsAlive();
const players=()=>Instance.GetAllPlayerControllers().filter(c=>c.IsValid()&&c.IsConnected());
const USE=1<<7,FIRE=1<<8,ALT=1<<9,RELOAD=1<<10,INSPECT=1<<12;
const log=m=>Console.Log('[VSEM '+DATA.kind+'] '+m);
const cmd=m=>Console.ServerCommand(m);
let host,pawn,hud,slot=-1,menu=false,ru=true,nextPaint=0,held=0,bindAt=0,joinedAt=0,disabled=false;
let labels={},cache={},envelope={},message='',messageEnd=0,save=null,raw='',canSave=false;
const tr=(en,russian)=>ru?russian:en;
function notice(text,sec=2){message=text;messageEnd=now()+sec;nextPaint=0}
function warp(pos,angles=A()){
    pawn.Teleport({position:pos,angles:A(angles.yaw),velocity:V()});
    pawn.SetEyeAngles(angles);
}
function load(){
    envelope={};canSave=false;save={schema:'vsem1/'+DATA.kind,records:{}};
    try{
        raw=Instance.GetSaveData()||'';
        if(raw&&raw!=='{}'){
            const obj=JSON.parse(raw);
            if(!obj||typeof obj!=='object'||Array.isArray(obj))return;
            envelope=obj;
            const data=obj['vsem_'+DATA.kind]??(obj.schema===save.schema?obj:null);
            if(data&&data.schema===save.schema&&data.records&&typeof data.records==='object')save=data;
        }
        ru=save.ru!==false;
        canSave=!Instance.IsDedicatedServer();
    }catch(e){log('Session records only')}
}
function store(){
    if(!canSave)return;
    try{
        if((Instance.GetSaveData()||'')!==raw){canSave=false;return}
        envelope['vsem_'+DATA.kind]=save;
        const s=JSON.stringify(envelope);
        if(s!==raw&&s.length<=14000){Instance.SetSaveData(s);raw=s}
    }catch(e){canSave=false}
}
function best(key,value,lower=false){
    let old=save.records[key];
    if(!Number.isFinite(value)||value<=0||(Number.isFinite(old)&&(lower?old<=value:old>=value)))return false;
    save.records[key]=value;store();return true;
}
function show(id,on){hud.SetHasClassForPlayer(slot,id,'Hidden',!on)}
function fields(panel,values){
    for(const k in values){
        const v=String(values[k]),key=panel+'/'+k;
        if(cache[key]===v)continue;
        hud.SetDialogVariableStringForPlayer(slot,panel,k,v);cache[key]=v;
    }
}
function bar(line,sub,tip=''){
    if(menu||now()<nextPaint)return;
    nextPaint=now()+.075;
    fields('Live',{line,sub,tip:now()<messageEnd?message:tip});
}
function drawMenu(head,sub,choices,foot,compact=false){
    labels={};
    const vars={head,sub,foot,locale:ru?'EN':'RU'};
    hud.SetHasClassForPlayer(slot,'Menu','Compact',compact);
    for(let i=0;i<6;i++){
        show('Row'+i,i*2<choices.length);
        for(let k=2*i;k<2*i+2;k++){
            const row=choices[k];
            show('Key'+k,!!row);
            if(!row)continue;
            labels['Key'+k]=row[0];vars['v'+k]=row[1];
            hud.SetHasClassForPlayer(slot,'Key'+k,'Hot',!!row[2]);
        }
    }
    fields('Menu',vars);
}
function present(open){
    menu=open;nextPaint=0;
    show('Menu',open);show('Live',!open);
    hud.SetInputCaptureEnabled(slot,open);
    if(open)mode.paint();
}
function choose(key){
    if(!menu||!pawn||!live(pawn))return;
    if(key==='Lang'){ru=!ru;save.ru=ru;store()}
    else if(key==='Close')mode.close();
    else if(labels[key])mode.action(labels[key]);
    if(menu)mode.paint();
}
function detach(){
    if(hud?.IsValid()&&slot>=0){
        hud.SetInputCaptureEnabled(slot,false);
        show('Menu',false);show('Live',false);
    }
    if(pawn)mode.stop();
    pawn=undefined;host=undefined;slot=-1;menu=false;
}
function tick(){
    Instance.SetNextThink(now()+1/64);
    if(disabled)return;
    const humans=players().filter(c=>!c.IsBot());
    if(humans.length!==1){
        if(host)detach();
        return;
    }
    const c=humans[0];
    if(host&&host!==c)detach();
    if(!host){
        hud=find('vsem_ui');if(!hud)return;
        host=c;slot=c.GetPlayerSlot();joinedAt=now()+1.4;bindAt=now()+.45;load();
    }
    if(!hud?.IsValid()){detach();return}
    if(c.GetTeamNumber()===0&&now()>joinedAt){c.JoinTeam(2);joinedAt=now()+5;return}
    const p=c.GetPlayerPawn();
    if(!live(p)||now()<bindAt)return;
    if(pawn!==p){
        pawn=p;cache={};held=0;messageEnd=0;
        mode.ready();present(true);log('ready');
    }
    let next=0;
    for(const k of [USE,RELOAD,INSPECT,FIRE,ALT])if(p.IsInputPressed(k))next|=k;
    const down=next&~held;held=next;
    if(menu){if(down&USE)choose('Close');return}
    mode.tick(down,now());
}
Instance.OnActivate(()=>{
    if(Instance.IsDedicatedServer()){disabled=true;return}
    for(const s of DATA.cfg)cmd(s);
    Instance.SetThink(tick);Instance.SetNextThink(now()+.2);
});
Instance.OnCustomHudClicked(({player,layout,buttonId})=>{
    if(player===host&&layout===hud&&menu&&hud.IsInputCaptureEnabled(slot))choose(buttonId);
});
Instance.OnPlayerChat(({player,text})=>{
    if(player!==host||!live(pawn))return;
    if(text==='!ru'||text==='!en'){ru=text==='!ru';save.ru=ru;store();if(menu)mode.paint();return}
    if(text==='!menu'){mode.open();return}
    mode.chat?.(text);
});
Instance.OnPlayerReset(({player})=>{
    if(player.GetPlayerController()!==host)return;
    if(pawn)mode.stop();
    pawn=undefined;bindAt=now()+.42;
});
Instance.OnPlayerDisconnect(({playerSlot})=>{if(slot===playerSlot)detach()});
Instance.OnModifyPlayerDamage(e=>{
    if(!host||!pawn)return;
    return mode.damage?mode.damage(e):{abort:true};
});


const mode=(()=>{
    const halls=DATA.galleries,items=DATA.items;
    let room=0,current=0,view=null,pick=null,nearby=null,aimTime=0,bookmarkOnly=false;
    const hallName=i=>pad(i+1)+'   '+(ru?halls[i].ru:halls[i].en);
    const data=()=>halls[room];
    function adjust(item,pos,yaw=0,roll=0,zoom=1){
        const obj=find('item_'+item.id);
        if(!obj?.IsValid())return false;
        const k=item.scale*zoom;
        const [dx,dy,dz]=item.center,a=yaw*Math.PI/180,b=roll*Math.PI/180;
        const u=dy*Math.cos(b)-dz*Math.sin(b);
        const v=dy*Math.sin(b)+dz*Math.cos(b);
        obj.SetModelScale(k);
        obj.Teleport({position:V(pos.x-k*(dx*Math.cos(a)-u*Math.sin(a)),
                            pos.y-k*(dx*Math.sin(a)+u*Math.cos(a)),pos.z-k*v),angles:A(yaw,0,roll)});
        return true;
    }
    function putBack(){
        if(view){
            const item=items[current];adjust(item,vec(item.pos));
        }
    }
    function stop(){
        if(!view)return;
        putBack();
        if(live(pawn))pawn.GetCustomCamera().SetMode(0);
        view=null;
    }
    function open(){stop();bookmarkOnly=false;present(true)}
    function go(i){
        stop();room=i;present(false);pick=null;aimTime=0;
        const h=data();warp(V(h.x,h.y-253,2),A(90,-10));
    }
    function close(){
        stop();present(false);pick=null;aimTime=0;
    }
    function render(){
        const obj=items[current];
        if(!adjust(obj,V(0,-982,105),view.turn,view.tilt,view.scale)){
            log('Model unavailable '+obj.id);
        }
    }
    function inspect(i){
        const item=items[i];if(!item)return;
        if(view)putBack();
        else{
            const cam=pawn.GetCustomCamera();
            cam.Teleport({position:V(0,-1130,105),angles:A()});cam.SetMode(1);
        }
        current=i;log('inspect '+(i+1));room=item.room;view={turn:0,tilt:0,scale:3.35};render();present(true);
    }
    function neighbours(direction){
        if(bookmarkOnly&&save.favs.length){
            const i=save.favs.indexOf(current);
            inspect(save.favs[cycle(i+direction,save.favs.length)]);return;
        }
        const h=data();
        inspect(h.start+cycle(current-h.start+direction,h.count));
    }
    function paint(){
        const h=data();
        if(!view){
            const opts=halls.map((g,k)=>['g'+k,hallName(k)+'   /   '+g.count,k===room]);
            opts.push(['star',tr('Favourites','Избранное')+'   '+save.favs.length],['walk',tr('Walk the gallery','Прогулка'),true]);
            drawMenu(tr('Collection','Коллекция')+'     /     '+items.length,
                tr('Choose a gallery or enter !item 125 in chat.','Выберите зал или введите !item 125 в чате.'),opts,
                tr('E   Details      F   Inspect      !menu   Galleries','E   Карточка      F   Осмотр      !menu   Залы'));return;
        }
        const item=items[current],star=save.favs.includes(current);
        const line=bookmarkOnly?tr('Favourites','Избранное'):hallName(room);
        const opts=[
            ['prev',tr('‹   Previous','‹   Назад')],['next',tr('Next   ›','Дальше   ›')],
            ['left','− 30°'],['right','+ 30°'],
            ['up',tr('Tilt up','Наклон вверх')],['down',tr('Tilt down','Наклон вниз')],
            ['in',tr('Zoom +','Ближе')],['out',tr('Zoom −','Дальше')],
            ['flip',tr('Reverse','Оборот')],['pin',star?tr('Unpin','Убрать'):tr('Pin','В избранное'),star],
            ['home',tr('All rooms','Все залы')],['back',tr('To cabinet','К витрине'),true]
        ];
        drawMenu(item.title,line+'    /    '+pad(current+1,3)+'    /    '+Math.round(view.scale/3.35*100)+'%',opts,
            ru?h.detail:h.sub,true);
    }
    function action(key){
        if(/^g[0-9]$/.test(key)){go(Number(key[1]));return}
        if(key==='walk'){close();return}
        if(key==='star'){
            if(save.favs.length){bookmarkOnly=true;inspect(save.favs[0])}
            else{close();notice(tr('Press F on an item and choose Pin.','Наведитесь на предмет, нажмите F и выберите «В избранное».'))}
            return;
        }
        if(!view)return;
        switch(key){
            case 'prev':neighbours(-1);return;
            case 'next':neighbours(1);return;
            case 'home':open();return;
            case 'back':go(room);return;
            case 'pin':{
                const i=save.favs.indexOf(current);
                if(i>=0){save.favs.splice(i,1);bookmarkOnly=false}
                else save.favs.push(current);
                store();return;
            }
            case 'left':view.turn-=30;break;
            case 'right':view.turn+=30;break;
            case 'up':view.tilt=clamp(view.tilt+15,-90,90);break;
            case 'down':view.tilt=clamp(view.tilt-15,-90,90);break;
            case 'flip':view.turn+=180;break;
            case 'out':view.scale=Math.max(1.1,view.scale-.6);break;
            case 'in':view.scale=Math.min(5.15,view.scale+.6);break;
        }
        render();
    }
    function gaze(){
        const eye=pawn.GetEyePosition(),a=pawn.GetEyeAngles(),yaw=a.yaw*Math.PI/180,pitch=a.pitch*Math.PI/180;
        const dy=Math.sin(yaw)*Math.cos(pitch);
        pick=null;nearby=null;
        for(const h of halls){
            const gap=h.y-38-eye.y;
            if(gap<-22||gap>458||Math.abs(eye.x-h.x)>549)continue;
            nearby=h;room=items[h.start].room;
            if(dy<=.1||gap<0)continue;
            const dist=gap/dy,x=eye.x+dist*Math.cos(yaw)*Math.cos(pitch),z=eye.z-dist*Math.sin(pitch);
            let radius=25;
            for(let i=h.start;i<h.start+h.count;i++){
                const it=items[i],d=Math.hypot(it.pos[0]-x,it.pos[2]-z);
                if(d<radius){pick=it;radius=d}
            }
        }
    }
    function tick(down,t){
        if(t>=aimTime||down&(USE|INSPECT)){gaze();aimTime=t+.06}
        if(down&INSPECT&&pick){bookmarkOnly=false;inspect(pick.id);return}
        if(down&USE){
            if(!pick){open();return}
            notice((ru?data().detail:data().sub)+'   ·   '+(pick.id-data().start+1)+' / '+data().count,3.2);
        }
        if(pick){
            bar(pad(pick.id+1,3)+'     '+pick.title,hallName(room),tr('E Details   /   F Inspect','E Карточка   /   F Осмотр'));
        }else{
            bar(nearby?hallName(room):'VSEM    /    MUSEUM',nearby?(ru?nearby.detail:nearby.sub):items.length+tr(' exhibits',' экспонатов'),
               tr('E Galleries   /   F Inspect','E Залы   /   F Осмотр'));
        }
    }
    function chat(text){
        const g=/^!hall\s+(10|[1-9])$/i.exec(text);
        if(g){go(Number(g[1])-1);return}
        const m=/^!item\s+(\d{1,3})$/i.exec(text);
        if(m&&items[Number(m[1])-1]){bookmarkOnly=false;inspect(Number(m[1])-1)}
    }
    function ready(){
        pawn.DestroyWeapons();pawn.GiveNamedItem('weapon_knife',true);
        save.favs=Array.isArray(save.favs)?save.favs.filter(n=>Number.isInteger(n)&&!!items[n]):[];
        for(const it of items)adjust(it,vec(it.pos));
        warp(V(0,-257,3));
    }
    return {tick,chat,action,ready,open,stop,paint,close};
})();
