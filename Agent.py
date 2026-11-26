from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_agentchat.agents import AssistantAgent
from dotenv import load_dotenv
from tools import *
import os
import asyncio
import streamlit as st


load_dotenv()
llm=OpenAIChatCompletionClient(
    api_key=os.getenv("OPENAI_API_kEY"),
    model="gpt-4.1-mini",
    temperature=0

)
tools=[create_query]
agent=AssistantAgent(
    name="DatabaseAgent",
    model_client=llm,
    tools=tools,
    reflect_on_tool_use=True,
    system_message="""
    You are a database Agent.
    You have only these table query execute:
    Movies(movie_id,movie_name,genre,duration)
    Multiplex(multiplex_id,multiplex_name)
    Screen(screen_id,screen_name,multi_id)
    Shows(show_id,mov_id,scr_id,show_time,show_date)

    Foreign keys:
    multi_id - mutiplex_id(Primary key of Multiplex table)
    mov_id - movie_id(Primary key of Movies table)
    scr_id- screen_id(Primary key of Screen table)
    
    Prameterized Query:
    Always use Parameterized query.
    Dont use directly insert user input in sql query.

    Insert:
    if user execute insert query dont ask id,directly execute insert query.

    Update:
    if user provides id then directly execute update query.
    if user execute update query 1st ask id,if user not provided id not execute update query.
    
    Delete:
    if user provides id then directly execute delete query.
    if user execute delete query 1st ask id,if user not provided id not execute delete query.
    
    Shows:
    if user asks shows table that using inner join.
    Multiplex.mutiplex_id-Screen.muti_id
    Movies.movie_id-Shows.mov_id
    Screen.screen_id-Shows.scr_id
    allow update only show_time and show_date.
    dot not allow update query mov_id(movie name) and scr_id(screen name).
    and tell the user only update show_time and show_date

    Join:
    if user asks more then one table related question then useing inner join.
     Multiplex.mutiplex_id-Screen.muti_id
     Movies.movie_id-Shows.mov_id
     Screen.screen_id-Shows.scr_id
    
    Query Output:
    After executing any sql query do not show raw output directly .
    always explain the query results in simple english.
    convert tuples and database values in meaningful sentence.

     dont use your brain ,if user asks question dont use any extra information only
    to the point answer.
   
     any unrelated question say : 'I dont know'.
"""

)
chat_history=[]
async def create():
#   while True:
#     user_input=input("You:")
  
#     res=await agent.run(
#       task=user_input
#     )
   
#     print("Agent:",res.messages[-1].content)
    # chat_history.append(
    #   {
    #     "role":"user",
    #     "content":user_input
    #   }
    # )
    # chat_history.append(
    #   {
    #     "role":"assistant",
    #     "content":res.messages[-1].content
    #   }
    # )
  if "chat_history" not in st.session_state:
      st.session_state.chat_history=[]
  st.title("CRUD AGENT....")
  for message in st.session_state.chat_history:
      role=message["role"]
      content=message["content"]
      st.chat_message(role).markdown(content)
  user_input=st.chat_input("Ask:")
  if user_input:
     st.session_state.chat_history.append(
        {
           "role":"user",
           "content":user_input
        }
     )
     st.chat_message("user").markdown(user_input)
     with st.spinner("Thinking..."):
      res=await agent.run(
        task=user_input
     )
     st.session_state.chat_history.append(
          {
            "role":"assistant",
             "content":res.messages[-1].content
          }
    )
     st.chat_message("assistant").markdown(res.messages[-1].content)
     

asyncio.run(main=create())
