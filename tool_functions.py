find_item_for_me = {'name': 'find_item_for_me', 
                      "description":"find an item that is currently on the screen and is Clickable, like, image, text, links, and so no.",
                      "parameters":{
        "type": "object",
        "properties": {
            "query": {"type": "string",
                       "description": "A description of what you want to click on, by mentioning the specific name, this could be like, image, text"
                       }


# when object found is not mentioned set it to"NOT FOUND"
        },
    },}


find_search = {'name': 'find_search_bar', 
                      "description":"I only need to find a search box, and a search query",
                      "parameters":{
        "type": "object",
        "properties": {
            "query_text_box": {"type": "string",
                       "description": "You have been given an image you need  to find a search box or a search bar  on a web browser, Spotify, Youtube, or any application on the screen. the search box may already have contain a search query so keep that one in mind. track the text that is found in the search box or search bar"
                       },
            "search_query": {"type": "string",
                       "description": "Bring out the search query. that describe what is need to be search for"
                       },
           
# when object found is not mentioned set it to"NOT FOUND"
        },
        "required": ['query_text_box','search_query']
    },}

find_send_message = {'name': 'find_message_box', 
                      "description":"I only need to find a search box, and a search query",
                      "parameters":{
        "type": "object",
        "properties": {
            "query_message_box": {"type": "string",
                       "description": "You have been given an image you need  to find a message box or a text area any application on the screen."
                       },
            "message_query": {"type": "string",
                       "description": "Bring out the message query. that describe what is need to be message to someone"
                       },
           
# when object found is not mentioned set it to"NOT FOUND"
        },
        "required": ['query_message_box','message_query']
    },}

find_scroll = {'name': 'scroll_page', 
                      "description":"only need to to scroll page up or scroll down (vertical), scroll left or scroll right (horizontal) ",
                      "parameters":{
        "type": "object",
        "properties": {
            "scroll_vertical": {"type": "string",
                       "description": "alow page to be scroll vertical which is but use keywords like 'scroll up' or 'scroll dow'"
                       },
            "scroll_horizontal": {"type": "string",
                       "description": "alow page to be scroll horizontal which is  but use keywords like 'scroll right' or 'scroll left' "
                       },
                    },
        "required": ['scroll_vertical', 'scroll_horizontal'] 
    },}



find_and_summarize = {'name': 'write_summary', 
                      "description":"The goal is to summarize a document which could be anything and any document language, in a writable document",
                      "parameters":{
        "type": "object",
        "properties": {
            "docs_summarize": {"type": "string",
                       "description": "Write a summarize documentation with some specifics,and keywords.the number of sentences may be given but if it was not given make it perfect. make sure to focus on context etc. this make be a a notepad open, text editor open, microsoft word open. if non of this document is open it will be impossible to write it os keep not"
                       },
                    },
        "required": ['docs_summarize']
    },}


find_and_code = {'name': 'write_codes', 
                      "description":"The goal is to write codes which could be anything and any programming language as well",
                      "parameters":{
        "type": "object",
        "properties": {
            "the_langue": {"type": "string",
                       "description": "Write code with some specifics which could be any programming language, and any library, plugins, SDK,  frameworks, packages etc."
                       },
            "the_codes": {"type": "string",
                       "description": "write only the programming codes"
                       },
                    },
        "required": ['the_langue', 'the_codes']
    },}
