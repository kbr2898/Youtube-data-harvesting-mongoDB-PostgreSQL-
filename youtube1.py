#UCetbG7PVdwtcuK-msn7YnYQ


import os

import pandas as pd
import psycopg2
import pymongo
import streamlit as st
from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()


def get_pg_connection():
    """Create a PostgreSQL connection from environment variables."""
    password = os.getenv("PG_PASSWORD")
    if not password:
        raise RuntimeError("PG_PASSWORD is not set. Copy .env.example to .env and configure it.")
    return psycopg2.connect(
        host=os.getenv("PG_HOST", "localhost"),
        user=os.getenv("PG_USER", "postgres"),
        password=password,
        database=os.getenv("PG_DB", "Youtube_data"),
        port=int(os.getenv("PG_PORT", "5432")),
    )


def get_mongo_client():
    """Create a MongoDB client from MONGODB_URI environment variable."""
    uri = os.getenv("MONGODB_URI")
    if not uri:
        raise RuntimeError("MONGODB_URI is not set. Copy .env.example to .env and configure it.")
    return pymongo.MongoClient(uri)



def Api_connect():
    Api_Id = os.getenv("YOUTUBE_API_KEY")
    if not Api_Id:
        raise RuntimeError("YOUTUBE_API_KEY is not set. Copy .env.example to .env and configure it.")

    api_service_name = 'youtube'

    api_version ='v3'

    youtube=build(api_service_name,api_version, developerKey = Api_Id)


    return youtube

youtube = Api_connect()

#get channels info
def get_channels_info(channel_id):

    request=youtube.channels().list(
                    part="snippet,contentDetails,statistics",
                    id=channel_id)

    response=request.execute()

    for i in response['items']:
            data=dict(channel_name=i['snippet']['title'],
                     channel_id=i['id'],
                     subscription_count=i['statistics']['subscriberCount'],
                     views=i['statistics']['viewCount'],
                     total_videos=i['statistics']['videoCount'],  # Change to total_videos,
                     channel_description=i['snippet']['description'],
                     playlist_id=i['contentDetails']['relatedPlaylists']['uploads'])
    return data

#get playlist ids
def get_playlist_info(channel_id):
    request = youtube.playlists().list(
    part="snippet,contentDetails",
    channelId=channel_id,
    maxResults=20
    )
    response = request.execute()
    All_data=[]
    for item in response['items']: 
        data={'playlistid':item['id'],
                'title':item['snippet']['title'],
                'channelid':item['snippet']['channelId'],
                'channelname':item['snippet']['channelTitle'],
                'publishedat':item['snippet']['publishedAt'],
                'videocount':item['contentDetails']['itemCount']
                }
        All_data.append(data)
    next_page_token = None
    next_page = True
    while next_page:

        request = youtube.playlists().list(
            part="snippet,contentDetails",
            channelId=channel_id,
            maxResults=50,
            pageToken=next_page_token
            )
        response = request.execute()

        for item in response['items']: 
            data={'playlistid':item['id'],
                    'title':item['snippet']['title'],
                    'channelid':item['snippet']['channelId'],
                    'channelname':item['snippet']['channelTitle'],
                    'publishedat':item['snippet']['publishedAt'],
                    'videocount':item['contentDetails']['itemCount']}
            All_data.append(data)
        next_page_token = response.get('nextPageToken')

        while next_page_token is not None:

            request = youtube.playlists().list(
                part="snippet,contentDetails",
                channelId=channel_id,
                maxResults=50
                )
            response = request.execute()

            for item in response['items']: 
                data={'playlistid':item['id'],
                      'title':item['snippet']['title'],
                      'channelid':item['snippet']['channelId'],
                      'channelname':item['snippet']['channelTitle'],
                      'publishedat':item['snippet']['publishedAt'],
                      'videocount':item['contentDetails']['itemCount']}
                All_data.append(data)
            next_page_token = response.get('nextPageToken')
            if  next_page_token is None:
                break
        if next_page_token is None:
            next_page=False
    return All_data

#get video ids
def get_channel_videos(channel_id):
    video_ids = []
    # get Uploads playlist id
    res = youtube.channels().list(id=channel_id, 
                                  part='contentDetails').execute()
    playlist_id = res['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    next_page_token = None
    videos_per_page = 20

    while True:
        res = youtube.playlistItems().list( 
                                           part = 'snippet',
                                           playlistId = playlist_id, 
                                           maxResults=videos_per_page ,
                                           pageToken = next_page_token).execute()
        
        for i in range(len(res['items'])):
            video_ids.append(res['items'][i]['snippet']['resourceId']['videoId'])
        next_page_token = res.get('nextPageToken')
        
        if next_page_token is None:
            break
    return video_ids

#get video information
def get_video_info(video_ids):
    video_data = []
    for video_id in video_ids:
        request = youtube.videos().list(
                    part="snippet,contentDetails,statistics",
                    id= video_id,
                    maxResults = 20)
        response = request.execute()
        for item in response["items"]:
            data = dict(channel_name = item['snippet']['channelTitle'],
                        channel_id = item['snippet']['channelId'],
                        video_id = item['id'],
                        title = item['snippet']['title'],
                        thumbnail = item['snippet']['thumbnails']['default']['url'],
                        description = item['snippet']['description'],
                        published_date = item['snippet']['publishedAt'],
                        duration = item['contentDetails']['duration'],
                        views = item['statistics']['viewCount'],
                        likes = item['statistics'].get('likeCount'),
                        comments = item['statistics'].get('commentCount'),
                        favorite_count = item['statistics']['favoriteCount'],
                        definition = item['contentDetails']['definition'],
                        caption_status = item['contentDetails']['caption']
                        )
            video_data.append(data)
    return video_data        
    
    #get comment information
def get_comment_info(video_ids):
        comment_data = []
        try:
                for video_id in video_ids:
                        request = youtube.commentThreads().list(
                                part = "snippet",
                                videoId = video_id,
                                maxResults = 20
                        )
                        response = request.execute()
                        
                        for item in response["items"]:
                                data = dict(
                                        comment_id = item["snippet"]["topLevelComment"]["id"],
                                        video_id = item["snippet"]["videoId"],
                                        comment_text = item["snippet"]["topLevelComment"]["snippet"]["textOriginal"],
                                        comment_author = item["snippet"]["topLevelComment"]["snippet"]["authorDisplayName"],
                                        comment_published = item["snippet"]["topLevelComment"]["snippet"]["publishedAt"])
                                comment_data.append(data)
        
        except:
           pass
        return comment_data

#upload to mongodb


client =get_mongo_client()
db = client['youtube_data']


def channel_details(channel_id):
    ch_details = get_channels_info(channel_id)
    pl_details = get_playlist_info(channel_id)
    vi_ids = get_channel_videos(channel_id)
    vi_details = get_video_info(vi_ids)
    com_details = get_comment_info(vi_ids)
    coll1 = db["channel_details"]
    coll1.insert_one({"channel_information":ch_details,"playlist_information":pl_details,"video_information":vi_details,
                     "comment_information":com_details})
    
    return "upload completed successfully"

def channels_table():
    mydb = get_pg_connection()
    cursor = mydb.cursor()
    drop_query = "drop table if exists channels"
    cursor.execute(drop_query)
    mydb.commit()
    try:
        create_query = '''create table if not exists channels(Channel_Name varchar(100),
                        channel_id varchar(80) primary key, 
                        subscription_count bigint, 
                        views bigint,
                        total_videos int,
                        channel_description text,
                        playlist_id varchar(50))'''
        cursor.execute(create_query)
        mydb.commit()
    except:
        st.write("Channels Table alredy created")    
    ch_list = []
    db = client["Youtube_data"]
    coll1 = db["channel_details"]
    for ch_data in coll1.find({},{"_id":0,"channel_information":1}):
        ch_list.append(ch_data["channel_information"])
    df = pd.DataFrame(ch_list)
    
    for index,row in df.iterrows():
        insert_query = '''INSERT into channels(channel_name,
                                                    channel_id,
                                                    subscription_count,
                                                    views,
                                                    total_videos,
                                                    channel_description,
                                                    playlist_id)
                                        VALUES(%s,%s,%s,%s,%s,%s,%s)'''
            
        values =(
                row['channel_name'],
                row['channel_id'],
                row['subscription_count'],
                row['views'],
                row['total_videos'],
                row['channel_description'],
                row['playlist_id'])
        try:                     
            cursor.execute(insert_query,values)
            mydb.commit()    
        except:
            st.write("Channels values are already inserted")
            
def playlists_table():
    mydb = get_pg_connection()
    cursor = mydb.cursor()
    drop_query = "drop table if exists playlists"
    cursor.execute(drop_query)
    mydb.commit()
    try:
        create_query = '''create table if not exists playlists(playlistid varchar(100) primary key,
                        title varchar(80), 
                        channelid varchar(100), 
                        channelname varchar(100),
                        publishedat timestamp,
                        videocount int
                        )'''
        cursor.execute(create_query)
        mydb.commit()
    except:
        st.write("Playlists Table alredy created")    
    db = client["Youtube_data"]
    coll1 =db["channel_details"]
    pl_list = []
    for pl_data in coll1.find({},{"_id":0,"playlist_information":1}):
        for i in range(len(pl_data["playlist_information"])):
                pl_list.append(pl_data["playlist_information"][i])
    df = pd.DataFrame(pl_list)
    
    for index,row in df.iterrows():
        insert_query = '''INSERT into playlists(playlistid,
                                                    title,
                                                    channelid,
                                                    channelname,
                                                    publishedat,
                                                    videocount)
                                        VALUES(%s,%s,%s,%s,%s,%s)'''            
        values =(
                row['playlistid'],
                row['title'],
                row['channelid'],
                row['channelname'],
                row['publishedat'],
                row['videocount'])
                
        try:                     
            cursor.execute(insert_query,values)
            mydb.commit()    
        except:
            st.write("Playlists values are already inserted")

def videos_table():
    mydb = get_pg_connection()
    cursor = mydb.cursor()
    drop_query = "drop table if exists videos"
    cursor.execute(drop_query)
    mydb.commit()
    try:
        create_query = '''create table if not exists videos(
                        channel_name varchar(150),
                        channel_id varchar(100),
                        video_id varchar(50) primary key, 
                        title varchar(150), 
                        tags text,
                        thumbnail varchar(225),
                        description text, 
                        published_date timestamp,
                        duration interval, 
                        views bigint, 
                        likes bigint,
                        comments int,
                        favorite_count int, 
                        definition varchar(10), 
                        caption_status varchar(50) 
                        )''' 
                        
        cursor.execute(create_query)             
        mydb.commit()
    except:
        st.write("Videos Table alrady created")
    vi_list = []
    db = client["Youtube_data"]
    coll1 = db["channel_details"]
    for vi_data in coll1.find({},{"_id":0,"video_information":1}):
        for i in range(len(vi_data["video_information"])):
            vi_list.append(vi_data["video_information"][i])
    df2 = pd.DataFrame(vi_list)
        
    
    for index, row in df2.iterrows():
        insert_query = '''
                    INSERT INTO videos (Channel_Name,
                        channel_id,
                        video_id, 
                        title, 
                        thumbnail,
                        description, 
                        published_date,
                        duration, 
                        views, 
                        likes,
                        comments,
                        favorite_Count, 
                        definition, 
                        caption_status 
                        )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                '''
        values = (
                    row['channel_name'],
                    row['channel_id'],
                    row['video_id'],
                    row['title'],
                    row['thumbnail'],
                    row['description'],
                    row['published_date'],
                    row['duration'],
                    row['views'],
                    row['likes'],
                    row['comments'],
                    row['favorite_count'],
                    row['definition'],
                    row['caption_status'])
                                
        try:    
            cursor.execute(insert_query,values)
            mydb.commit()
        except:
            st.write("videos values already inserted in the table")
        
def comments_table():
    
    mydb = get_pg_connection()
    cursor = mydb.cursor()
    drop_query = "drop table if exists comments"
    cursor.execute(drop_query)
    mydb.commit()
    try:
        create_query = '''CREATE TABLE if not exists comments(comment_id varchar(100) primary key,
                       video_id varchar(80),
                       comment_text text, 
                       comment_author varchar(150),
                       comment_published timestamp)'''
        cursor.execute(create_query)
        mydb.commit()
        
    except:
        st.write("Commentsp Table already created")
    com_list = []
    db = client["Youtube_data"]
    coll1 = db["channel_details"]
    for com_data in coll1.find({},{"_id":0,"comment_information":1}):
        for i in range(len(com_data["comment_information"])):
            com_list.append(com_data["comment_information"][i])
    df3 = pd.DataFrame(com_list)
    for index, row in df3.iterrows():
            insert_query = '''
                INSERT INTO comments (comment_id,
                                      video_id ,
                                      comment_text,
                                      comment_author,
                                      comment_published)
                VALUES (%s, %s, %s, %s, %s)
            '''
            values = (
                row['comment_id'],
                row['video_id'],
                row['comment_text'],
                row['comment_author'],
                row['comment_published']
            )
            try:
                cursor.execute(insert_query,values)
                mydb.commit()
            except:
               st.write("This comments are already exist in comments table")
def tables():
    channels_table()
    playlists_table()
    videos_table()
    comments_table()
    return "Tables Created successfully"

def show_channels_table():
    ch_list = []
    db = client["Youtube_data"]
    coll1 = db["channel_details"] 
    for ch_data in coll1.find({},{"_id":0,"channel_information":1}):
        ch_list.append(ch_data["channel_information"])
    channels_table = st.dataframe(ch_list)
    return channels_table

def show_playlists_table():
    db = client["Youtube_data"]
    coll1 =db["channel_details"]
    pl_list = []
    for pl_data in coll1.find({},{"_id":0,"playlist_information":1}):
        for i in range(len(pl_data["playlist_information"])):
                pl_list.append(pl_data["playlist_information"][i])
    playlists_table = st.dataframe(pl_list)
    return playlists_table

def show_videos_table():
    vi_list = []
    db = client["Youtube_data"]
    coll2 = db["channel_details"]
    for vi_data in coll2.find({},{"_id":0,"video_information":1}):
        for i in range(len(vi_data["video_information"])):
            vi_list.append(vi_data["video_information"][i])
    videos_table = st.dataframe(vi_list)
    return videos_table

def show_comments_table():
    com_list = []
    db = client["Youtube_data"]
    coll3 = db["channel_details"]
    for com_data in coll3.find({},{"_id":0,"comment_information":1}):
        for i in range(len(com_data["comment_information"])):
            com_list.append(com_data["comment_information"][i])
    comments_table = st.dataframe(com_list)
    return comments_table

with st.sidebar:
    st.title(":grey[YOUTUBE DATA HARVESTING AND WAREHOUSING USING MongoDB AND SQL]")
    st.header("SKILL TAKE AWAY")
    st.caption('Python scripting')
    st.caption("Data Collection")
    st.caption("MongoDB")
    st.caption("API Integration")
    st.caption("Data Managment using MongoDB and SQL")

    channel_id = st.text_input("Enter the Channel id")
channels = channel_id.split(',')
channels = [ch.strip() for ch in channels if ch]
if st.button("Collect and Store data"):
    for channel in channels:
        ch_ids = []
        db = client["Youtube_data"]
        coll1 = db["channel_details"]
        for ch_data in coll1.find({},{"_id":0,"channel_information":1}):
            ch_ids.append(ch_data["channel_information"]["Channel_Id"])
        if channel in ch_ids:
            st.success("Channel details of the given channel id: " + channel + " already exists")
        else:
            output = channel_details(channel)
            st.success(output)
            
if st.button("Migrate data to SQL"):
    display = tables()
    st.success(display)
    
show_table = st.radio("SELECT THE TABLE FOR VIEW",(":blue[channels]",":green[playlists]",":yellow[videos]",":orange[comments]"))
if show_table == ":blue[channels]":
    show_channels_table()
elif show_table == ":green[playlists]":
    show_playlists_table()
elif show_table ==":yellow[videos]":
    show_videos_table()
elif show_table == ":orange[comments]":
    show_comments_table()
#SQL connection
mydb = get_pg_connection()
cursor = mydb.cursor()

question = st.selectbox(
    'Please Select Your Question',
    ('1. All the videos and the Channel Name',
     '2. Channels with most number of videos',
     '3. 10 most viewed videos',
     '4. Comments in each video',
     '5. Videos with highest likes',
     '6. likes of all videos',
     '7. views of each channel',
     '8. videos published in the year 2022',
     '9. average duration of all videos in each channel',
     '10. videos with highest number of comments'))

if question == '1. All the videos and the Channel Name':
    query1 = "select title as videos, channel_name as channelname from videos;"
    cursor.execute(query1)
    mydb.commit()
    t1=cursor.fetchall()
    st.write(pd.DataFrame(t1, columns=["Video Title","Channel Name"]))
elif question == '2. channels with most number of videos':
    query2 = "select channel_name as channelname,Total_Videos as NO_Videos from channels order by total_videos desc;"
    cursor.execute(query2)
    mydb.commit()
    t2=cursor.fetchall()
    st.write(pd.DataFrame(t2, columns=["channel name","No Of videos"]))
elif question == '3. 10 most viewed videos':
    query3 = '''select Views as views , channel_name as channelname,Title as videotitle from videos 
                        where Views is not null order by Views desc limit 10;'''
    cursor.execute(query3)
    mydb.commit()
    t3 = cursor.fetchall()
    st.write(pd.DataFrame(t3, columns = ["views","channel name","video title"]))
elif question == '4. Comments in each video':
    query4 = "select Comments as No_comments ,title as videotitle from videos where Comments is not null;"
    cursor.execute(query4)
    mydb.commit()
    t4=cursor.fetchall()
    st.write(pd.DataFrame(t4, columns=["No Of Comments", "Video Title"]))
elif question == '5. Videos with highest likes':
    query5 = '''select Title as videotitle, channel_name as channelname, Likes as likescount from videos 
                       where Likes is not null order by Likes desc;'''
    cursor.execute(query5)
    mydb.commit()
    t5 = cursor.fetchall()
    st.write(pd.DataFrame(t5, columns=["video title","channel name","like count"]))
elif question == '6. likes of all videos':
    query6 = '''select Likes as likeCount,title as videotitle from videos;'''
    cursor.execute(query6)
    mydb.commit()
    t6 = cursor.fetchall()
    st.write(pd.DataFrame(t6, columns=["like count","video title"]))
elif question == '7. views of each channel':
    query7 = "select channel_name as channelname, Views as channelviews from channels;"
    cursor.execute(query7)
    mydb.commit()
    t7=cursor.fetchall()
    st.write(pd.DataFrame(t7, columns=["channel name","total views"]))
elif question == '8. videos published in the year 2022':
    query8 = '''select Title as Video_Title, Published_Date as VideoRelease, Channel_Name as ChannelName from videos 
                where extract(year from Published_Date) = 2022;'''
    cursor.execute(query8)
    mydb.commit()
    t8=cursor.fetchall()
    st.write(pd.DataFrame(t8,columns=["Name", "Video Publised On", "ChannelName"]))
elif question == '9. average duration of all videos in each channel':
    query9 =  "SELECT Channel_Name as ChannelName, AVG(Duration) AS average_duration FROM videos GROUP BY Channel_Name;"
    cursor.execute(query9)
    mydb.commit()
    t9=cursor.fetchall()
    t9 = pd.DataFrame(t9, columns=['ChannelTitle', 'Average Duration'])
    T9=[]
    for index, row in t9.iterrows():
        channel_title = row['ChannelTitle']
        average_duration = row['Average Duration']
        average_duration_str = str(average_duration)
        T9.append({"Channel Title": channel_title ,  "Average Duration": average_duration_str})
    st.write(pd.DataFrame(T9))
elif question == '10. videos with highest number of comments':
    query10 = '''select Title as VideoTitle, Channel_Name as ChannelName, Comments as Comments from videos 
                       where Comments is not null order by Comments desc;'''
    cursor.execute(query10)
    mydb.commit()
    t10=cursor.fetchall()
    st.write(pd.DataFrame(t10, columns=['Video Title', 'Channel Name', 'NO Of Comments']))
