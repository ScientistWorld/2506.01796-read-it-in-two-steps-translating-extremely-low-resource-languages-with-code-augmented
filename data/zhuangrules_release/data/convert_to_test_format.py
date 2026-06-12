import json
import random
import argparse

def process_data(data_path, output_path, dict_output_path):
    random.seed(42)

    # Load the JSON data from the specified file
    with open(data_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    output = []
    dictionarioes = []

    for item in data:
        try:
            item['examples'] = [_ for _ in item['examples']]
        except:
            print(item)
        if len(item['examples']) == 0:
            continue

        for index in range(len(item['examples'])):
            related_word_list = list(item['examples'][index]['related_words'].items())
            random.shuffle(related_word_list)
            shuffled_related_word_dict = dict(related_word_list)
            item['examples'][index]['original_related_words'] = item['examples'][index]['related_words']
            item['examples'][index]['related_words'] = shuffled_related_word_dict

        dictionarioes.append(item['description'])

        for ex in item['examples']:
            output.append({
                "zh": ex['zh'],
                "za": ex['za'],
                "description": item['description'],
                "original_related_words": ex['original_related_words'],
                "related_words": ex['related_words'],
                "examples": [_ for _ in item['examples'] if _['zh'] != ex['zh']],
                "id": ex['test_instance_id']
            })

    # Save the shuffled output to the specified file
    with open(output_path, 'w', encoding='utf-8') as outfile:
        json.dump(output, outfile, ensure_ascii=False, indent=2)

    # Save unique dictionary descriptions to the specified file
    if dict_output_path is not None:
        dictionarioes = list(set(dictionarioes))
        with open(dict_output_path, 'w', encoding='utf-8') as dictfile:
            json.dump(dictionarioes, dictfile, ensure_ascii=False, indent=2)

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description="Process Zhuang grammar data.")
    parser.add_argument('--data-path', type=str, default='data/zhuangrules_v0.json', help="Path to the input JSON data file.")
    parser.add_argument('--output-path', type=str, default='data/zhuangrules_v0_for_test.json', help="Path to save the shuffled output JSON file for test.")
    parser.add_argument('--dict-output-path', type=str, default=None, help="Path to save the dictionary output.")

    # Parse the arguments
    args = parser.parse_args()

    # Call the processing function
    process_data(args.data_path, args.output_path, args.dict_output_path)

if __name__ == "__main__":
    main()
