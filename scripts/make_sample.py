"""Writes data/sample_papers.json: 80 FICTIONAL paper records on "AI for
agriculture" (5 sub-fields), used for the offline demo and the tests.
Titles, authors and abstracts are invented; none of them is a real paper."""

import json
import random
from pathlib import Path

random.seed(7)
FIRST = ["Asha", "Ravi", "Meera", "Imran", "Kavya", "Arjun", "Fatima", "Rohit", "Sneha", "Vikram", "Zoya", "Nikhil",
         "Priya", "Sameer", "Ananya", "Faisal", "Divya", "Karan", "Neha", "Tariq"]
LAST = ["Sharma", "Iyer", "Khan", "Reddy", "Patel", "Das", "Nair", "Ansari", "Gupta", "Menon", "Qureshi", "Singh",
        "Bose", "Joshi", "Rao", "Siddiqui"]
TOPICS = {
    "disease": {
        "titles": ["Lightweight CNN for {crop} leaf disease detection on smartphones",
                   "Transfer learning for {crop} blight classification from field images",
                   "Vision transformer for early {crop} rust detection",
                   "Few-shot learning of {crop} leaf spot from farmer photos"],
        "body": ["We train a convolutional neural network on {n} labelled leaf images of {crop} to detect fungal and "
                 "bacterial disease.", "Images captured with low-cost smartphones under field lighting are augmented "
                 "with rotation and colour jitter.", "The model reaches {acc}% accuracy and runs offline on Android "
                 "phones in under 200 ms.", "Grad-CAM heat maps show the network attends to lesions and spots on the "
                 "leaf surface.", "We release a dataset of diseased and healthy leaves photographed in farms."],
        "years": (2018, 2025), "venue": "Computers and Electronics in Agriculture"},
    "yield": {
        "titles": ["Satellite remote sensing for {crop} yield prediction at district scale",
                   "Sentinel-2 NDVI time series and LSTM for {crop} yield forecasting",
                   "Combining weather and vegetation indices to estimate {crop} production",
                   "Random forest yield models from multispectral satellite imagery of {crop}"],
        "body": ["We forecast {crop} yield from Sentinel-2 and Landsat multispectral imagery and vegetation indices such "
                 "as NDVI and EVI.", "Rainfall, temperature and soil moisture reanalysis data are fused with the "
                 "satellite time series.", "A recurrent LSTM network predicts district yield two months before harvest "
                 "with an RMSE of {rmse} tonnes per hectare.", "Gradient boosting and random forest baselines are "
                 "compared across {n} districts and seasons.", "Results support crop insurance and food security "
                 "planning."],
        "years": (2017, 2025), "venue": "Remote Sensing of Environment"},
    "irrigation": {
        "titles": ["IoT soil moisture sensors and reinforcement learning for smart irrigation of {crop}",
                   "Low-power LoRa sensor network for precision drip irrigation",
                   "Edge computing controller for water-saving irrigation scheduling",
                   "Predicting evapotranspiration with sensors and machine learning for {crop} fields"],
        "body": ["We deploy a wireless sensor network of soil moisture, humidity and temperature probes connected over "
                 "LoRaWAN.", "A reinforcement learning agent schedules drip irrigation valves to keep root-zone "
                 "moisture in range.", "Compared with fixed schedules, water use falls by {saving}% without loss of "
                 "yield.", "Sensor nodes run on solar power and an edge microcontroller makes decisions without the "
                 "cloud.", "Evapotranspiration estimates from weather stations guide the controller."],
        "years": (2017, 2024), "venue": "Agricultural Water Management"},
    "price": {
        "titles": ["Forecasting {crop} mandi prices with deep learning and market arrivals",
                   "Price volatility prediction for vegetable markets using ARIMA and LSTM",
                   "Machine learning for agricultural commodity price forecasting from news and arrivals",
                   "Transformer models for wholesale {crop} price prediction"],
        "body": ["We forecast wholesale {crop} prices in regulated mandi markets from daily arrivals, past prices and "
                 "festival calendars.", "ARIMA, Prophet and LSTM models are compared on {n} markets over several "
                 "years.", "Adding news sentiment and diesel prices lowers mean absolute percentage error to {mape}%.",
                 "Accurate price forecasts help farmers decide when and where to sell produce.", "Supply shocks from "
                 "unseasonal rain cause the largest forecast errors."],
        "years": (2018, 2025), "venue": "Agricultural Economics"},
    "llm": {
        "titles": ["Large language model chatbot for farmer advisory in local languages",
                   "Retrieval-augmented generation for agricultural extension questions",
                   "Evaluating LLM answers to {crop} farming queries in Hindi",
                   "Voice assistant with speech recognition and LLMs for smallholder farmers"],
        "body": ["We build a conversational assistant that answers farmers' questions using a large language model "
                 "grounded in extension manuals.", "Retrieval-augmented generation retrieves passages on pests, "
                 "fertiliser and government schemes before answering.", "Speech recognition and text-to-speech let "
                 "farmers ask in Hindi, Marathi or Telugu by voice.", "Agronomists rated {acc}% of answers correct and "
                 "safe; hallucinations were reduced by citing sources.", "We discuss prompt design, evaluation and the "
                 "risk of wrong advice."],
        "years": (2022, 2026), "venue": "arXiv"},
}
CROPS = ["rice", "wheat", "tomato", "potato", "cotton", "maize", "chilli", "onion", "sugarcane", "soybean"]
papers = []
for topic, spec in TOPICS.items():
    for i in range(16):
        crop = random.choice(CROPS)
        title = spec["titles"][i % 4].format(crop=crop)
        if i >= 4:
            title += random.choice([" in India", ": a case study", " with explainable AI", " for smallholders",
                                    " under climate variability", " using open data", " at scale", ""])
        vals = dict(crop=crop, n=random.randint(800, 20000), acc=random.randint(84, 98), rmse=round(random.uniform(0.2, 0.8), 2),
                    saving=random.randint(18, 45), mape=round(random.uniform(4, 12), 1))
        sents = random.sample(spec["body"], 4)
        abstract = " ".join(s.format(**vals) for s in sents)
        lo, hi = spec["years"]
        year = min(hi, lo + int(random.triangular(0, hi - lo, hi - lo)))
        authors = [f"{random.choice(FIRST)} {random.choice(LAST)}" for _ in range(random.randint(2, 5))]
        papers.append({"title": title + f" [sample {len(papers) + 1}]", "abstract": abstract, "authors": authors,
                       "year": year, "venue": spec["venue"] + " (sample)", "citations": int(random.paretovariate(1.3) * 4),
                       "source": "sample", "url": "", "keywords": [topic]})
Path(__file__).resolve().parent.parent.joinpath("data", "sample_papers.json").write_text(
    json.dumps({"note": "Fictional papers for the demo and tests. None of these is a real publication.",
                "topic": "AI for agriculture", "papers": papers}, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(papers))
