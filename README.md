# localdict
A local command-line utility that will accept a word and return the dictionary definition of said word

## Features
- Autocorrect: Using the autocorrect python library common misspellings will show 4 options closest to the possible correct spelling. 
- Live lookup: Using the merriam-webser dictionary API new definitions will be called with the most relevant information.
- Local caching: To save API calls on common words; each definition will be saved as a json file (roughly 1.5kb each) and used as such after the first call.

## Upcoming Optional Features
Using runtime flags, each of these will perform a similar lookup for the provided word
- synonyms: Words of similar or same definition
- antonyms: Words of opposite definition

# Output
<img width="584" height="268" alt="image" src="https://github.com/user-attachments/assets/7f2468ce-4161-469a-8def-4e4d173ed3a8" />

